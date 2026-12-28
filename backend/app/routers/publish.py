from fastapi import APIRouter, Body
from fastapi.responses import JSONResponse

from app.services import publish, registry_pr
from app.services.package import Refused

router = APIRouter(prefix="/api/publish", tags=["publish"])


@router.get("/{pid}")
def status(pid: str):
    return publish.status(pid)


@router.post("/{pid}")
def prepare(pid: str, body: dict | None = Body(None)):
    b = body or {}
    try:
        return publish.prepare(pid, str(b.get("url") or ""), str(b.get("publisher") or ""), str(b.get("passphrase") or ""), b.get("sign", True) is not False, b.get("anyway") is True)
    except Refused as exc:
        return JSONResponse(exc.body(), status_code=exc.status)


@router.post("/{pid}/send")
def send(pid: str):
    return publish.send(pid)


def _checkout(body: dict | None) -> str | None:
    chosen = (body or {}).get("checkout")
    if chosen is not None and not isinstance(chosen, str):
        raise ValueError("checkout is the path of a form.ext-registry checkout")
    return chosen or None


def _names(body: dict | None, key: str) -> list[str] | None:
    given = (body or {}).get(key)
    if given is not None and (not isinstance(given, list) or any(not isinstance(n, str) for n in given)):
        raise ValueError(f"{key} is a list of file and folder names")
    return given


@router.post("/{pid}/registry")
def submit(pid: str, body: dict | None = Body(None)):
    return publish.submit(pid, _checkout(body), _names(body, "include"), (body or {}).get("add_files") is True)


@router.get("/{pid}/registry/pull-request")
def pull_request_ready(pid: str):
    return registry_pr.readiness()


@router.post("/{pid}/registry/pull-request")
def pull_request(pid: str, body: dict | None = Body(None)):
    try:
        return registry_pr.open_pull_request(pid, _checkout(body), _names(body, "include"), _names(body, "seen"))
    except registry_pr.Needs as exc:
        return JSONResponse({"detail": exc.message, "needs": exc.needs}, status_code=exc.status)


@router.post("/{pid}/registry/reveal")
def reveal_registry(pid: str):
    return publish.reveal_registry(pid)


@router.post("/{pid}/reveal")
def reveal(pid: str):
    return publish.reveal(pid)
