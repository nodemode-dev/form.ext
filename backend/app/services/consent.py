import contextvars
import hmac
import os
import secrets
import threading
import time
import unicodedata

from app.services.bus import bus

MODES = ("ask", "allowed", "blocked")
WAIT = 120.0
BLOCKED = "Outside agents are blocked in form.ext's Settings, Developer, Outside agents, so this call was refused. Tell the person where to change it and stop; do not retry."
DENIED = "The person did not allow this in the form.ext window, so it was refused. Do not retry unless they ask you to."
NO_WINDOW = "form.ext asks the person before an outside agent changes anything, and no form.ext window is open to ask. Ask them to open form.ext, or to choose Allowed in Settings, Developer, Outside agents."
TIMED_OUT = "Nobody answered in the form.ext window in time, so this call was refused. Ask the person to look at the form.ext window, then retry."
BLOCKED_TAB = "Agents are blocked in form.ext's Settings, Developer, Outside agents, and that stops this tab's changes too, so this call was refused. Tell the person where to change it and stop; do not retry."
BUSY = "Too many requests are already waiting for the person in the form.ext window, so this call was refused. Wait for them to answer, then retry one at a time."
MAX_WAITING = 8
ANSWERS = ("deny", "once", "always")
ALWAYS_COVERS = "all"
SHOWN = ("id", "tool", "title", "project", "at", "agent", "what", "answers", "always", "expires")

_lock = threading.Lock()
_pending: dict[str, dict] = {}
_windows = {"count": 0}
_tabs: dict[str, str] = {}
_inapp = contextvars.ContextVar("formext_inapp", default=False)
_agent = contextvars.ContextVar("formext_agent", default="")


def open_tab(token: str, path: str) -> None:
    with _lock:
        _tabs[token] = path


def close_tab(token: str | None) -> None:
    with _lock:
        path = _tabs.pop(token, None) if token else None
    if path:
        try:
            os.unlink(path)
        except OSError:
            pass


def close_tabs() -> None:
    for token in list(_tabs):
        close_tab(token)


def is_tab(value) -> bool:
    if not isinstance(value, str) or not value:
        return False
    with _lock:
        live = list(_tabs)
    return any(hmac.compare_digest(value.encode("utf-8"), t.encode("utf-8")) for t in live)


def from_tab(value) -> contextvars.Token:
    return _inapp.set(is_tab(value))


def end_tab(mark: contextvars.Token) -> None:
    _inapp.reset(mark)


def own_tab() -> bool:
    return _inapp.get()


def clean_name(value) -> str:
    text = " ".join(value.split()) if isinstance(value, str) else ""
    return "".join(c for c in text if c.isprintable())[:80]


def from_agent(value) -> contextvars.Token:
    return _agent.set(clean_name(value))


def end_agent(mark: contextvars.Token) -> None:
    _agent.reset(mark)


def agent() -> str:
    return _agent.get()


def access() -> str:
    from app.services import settings

    mode = settings.get().get("agent_access")
    return mode if mode in MODES else "ask"


def window_opened() -> None:
    with _lock:
        _windows["count"] += 1


def window_closed() -> None:
    with _lock:
        _windows["count"] = max(0, _windows["count"] - 1)


def windows() -> int:
    with _lock:
        return _windows["count"]


def pending() -> list[dict]:
    with _lock:
        items = sorted(_pending.values(), key=lambda r: r["at"])
        return [{k: r[k] for k in SHOWN} for r in items if r["answer"] is None]


def answer(request_id: str, choice: str) -> bool:
    from app.services import settings

    if choice not in ("deny", "once", "always"):
        raise ValueError("answer is deny, once or always")
    with _lock:
        item = _pending.get(request_id)
        if item is None or item["answer"] is not None:
            return False
        item["answer"] = choice
    if choice == "always":
        settings.update({"agent_access": "allowed"}, window=True)
    item["done"].set()
    bus.emit("agents.answered", {"id": request_id, "reason": "answered"})
    return True


def shown(text: str) -> str:
    return "".join(f"\\u{ord(c):04x}" if unicodedata.category(c) in ("Cc", "Cf", "Zl", "Zp") else c for c in text)


def _what(tool: str, title: str, project: str, local: dict | None) -> str:
    said = f"run {title} ({tool})" + (f" in the project {shown(project)}" if project else "")
    named = [f"{key} {shown(value)}" for key, value in (local or {}).items() if isinstance(value, str) and value]
    return said + (", with the local path " + ", ".join(named) if named else "")


def check(tool: str, title: str, args: dict, local: dict | None = None) -> str | None:
    mode = access()
    if mode == "blocked":
        return BLOCKED_TAB if _inapp.get() else BLOCKED
    if _inapp.get() or mode == "allowed":
        return None
    if windows() < 1:
        return NO_WINDOW
    now, project = time.time(), str(args.get("id") or "")
    item = {"id": secrets.token_urlsafe(12), "tool": tool, "title": title, "project": project, "at": now, "agent": _agent.get(),
            "what": _what(tool, title, project, local), "answers": list(ANSWERS), "always": ALWAYS_COVERS,
            "expires": now + WAIT, "answer": None, "done": threading.Event()}
    with _lock:
        if sum(1 for r in _pending.values() if r["answer"] is None) >= MAX_WAITING:
            return BUSY
        _pending[item["id"]] = item
    bus.emit("agents.ask", {"id": item["id"], "expires": item["expires"]})
    try:
        item["done"].wait(WAIT)
    finally:
        with _lock:
            _pending.pop(item["id"], None)
        if item["answer"] is None:
            bus.emit("agents.answered", {"id": item["id"], "reason": "expired"})
    if item["answer"] in ("once", "always"):
        return None
    return DENIED if item["answer"] == "deny" else TIMED_OUT
