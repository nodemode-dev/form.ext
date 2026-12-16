import asyncio
import re
import secrets
import threading

from fastapi import APIRouter, Body, HTTPException, Request

from app.services import providers, settings, window_key

router = APIRouter(tags=["assistant"])
KEPT = 8
TOOL_NAME = re.compile(r"^[A-Za-z0-9_-]{1,64}$")
SYSTEM = ("You are the assistant inside form.ext, the Form family's extension studio: it makes, previews, checks, packages, signs and "
          "publishes extensions for the Form apps. You act only through the tools you are given; each one runs one of form.ext's own "
          "commands, the same ones its menus and shortcuts run, in the open window. Use a tool only when the person asks for that action. "
          "Answer in short, plain sentences and say which commands you ran.")
_talks: dict[str, providers.Conversation] = {}
_lock = threading.Lock()


def _window(request: Request) -> None:
    if not window_key.valid(request.headers.get(window_key.HEADER)):
        raise HTTPException(403, window_key.REFUSED)


def _stored() -> tuple[dict, dict]:
    current = settings.get()
    raw = current.get("assistant")
    return providers.normalised(current.get("providers")), {"enabled": bool(raw.get("enabled")) if isinstance(raw, dict) else False}


def _view(data: dict, assistant: dict) -> dict:
    return {"providers": data, "assistant": assistant, "keys": providers.key_views(data),
            "presets": [{"id": p.id, "name": p.name, "base_url": p.base_url, "local": p.local} for p in providers.PRESETS]}


@router.get("/api/providers")
async def read(request: Request) -> dict:
    _window(request)
    return _view(*_stored())


@router.put("/api/providers")
async def write(request: Request, body: dict = Body(...)) -> dict:
    _window(request)
    data, assistant = _stored()
    patch: dict = {}
    if "providers" in body:
        data = providers.normalised(body["providers"])
        try:
            providers.check(data)
        except providers.ProviderError as exc:
            raise HTTPException(400, str(exc)) from None
        patch["providers"] = data
    if isinstance(body.get("assistant"), dict):
        assistant = {"enabled": bool(body["assistant"].get("enabled"))}
        patch["assistant"] = assistant
    if patch:
        settings.update(patch, window=True)
    return _view(data, assistant)


@router.post("/api/providers/key")
async def set_key(request: Request, body: dict = Body(...)) -> dict:
    _window(request)
    data, assistant = _stored()
    if not providers.find(data, str(body.get("id") or "")):
        raise HTTPException(404, "no such provider")
    try:
        if body.get("key"):
            await asyncio.to_thread(providers.key_set, str(body["id"]), str(body["key"]))
        else:
            await asyncio.to_thread(providers.key_clear, str(body["id"]))
    except providers.ProviderError as exc:
        raise HTTPException(400, str(exc)) from None
    return _view(data, assistant)


@router.get("/api/providers/models")
async def list_models(request: Request, id: str) -> dict:
    _window(request)
    data, _ = _stored()
    p = providers.find(data, id)
    if p is None:
        raise HTTPException(404, "no such provider")
    try:
        return {"models": await asyncio.to_thread(providers.models, p)}
    except providers.ProviderError as exc:
        raise HTTPException(502, str(exc)) from None


def _tools(raw: object) -> list[dict]:
    out = []
    for t in raw if isinstance(raw, list) else []:
        if isinstance(t, dict) and TOOL_NAME.match(str(t.get("name") or "")):
            out.append({"name": t["name"], "description": str(t.get("description") or t["name"])[:1024], "schema": {"type": "object", "properties": {}}})
    return out[:128]


def _keep(talk: providers.Conversation) -> str:
    sid = secrets.token_urlsafe(12)
    with _lock:
        _talks[sid] = talk
        for old in list(_talks)[:-KEPT]:
            del _talks[old]
    return sid


@router.post("/api/assistant")
async def ask(request: Request, body: dict = Body(...)) -> dict:
    """One step of a conversation. The window sends a question with its command list as tools, or the results of the commands the
    model asked for; the answer is the model's text and the commands it asks for next, which the window runs itself."""
    _window(request)
    data, assistant = _stored()
    if not assistant["enabled"]:
        raise HTTPException(409, "The assistant is off. Turn it on in Preferences, Providers.")
    p = providers.find(data)
    sid = str(body.get("session") or "")
    try:
        if sid:
            with _lock:
                talk = _talks.get(sid)
            if talk is None:
                raise HTTPException(410, "That conversation has ended; ask again.")
            results = [r for r in body.get("results") or [] if isinstance(r, dict)]
            talk.answer([({"id": str(r.get("id") or "")}, str(r.get("text") or "")[:20000]) for r in results])
        else:
            question = str(body.get("question") or "").strip()
            if not question:
                raise HTTPException(400, "ask a question")
            talk = providers.Conversation(p, SYSTEM, question, _tools(body.get("tools")))
            sid = _keep(talk)
        text, calls = await asyncio.to_thread(talk.step)
    except providers.ProviderError as exc:
        raise HTTPException(502, str(exc)) from None
    return {"session": sid, "text": text, "calls": [{"id": c["id"], "name": c["name"]} for c in calls], "provider": p["name"], "model": p["model"]}
