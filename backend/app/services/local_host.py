import json
from urllib.parse import urlparse

from app.services.window_key import INPROCESS

LOOPBACK = {"localhost", "127.0.0.1", "::1", "tauri.localhost"}
REFUSED = "form.ext answers only requests addressed to this computer (localhost or 127.0.0.1)"


def loopback(netloc: str | None) -> bool:
    if not netloc:
        return False
    try:
        return (urlparse(f"//{netloc}").hostname or "") in LOOPBACK
    except ValueError:
        return False


def origin_ok(origin: str | None, host: str | None) -> bool:
    if not loopback(host):
        return False
    if not origin:
        return True
    try:
        parsed = urlparse(origin)
        return parsed.scheme in ("http", "https", "tauri") and (parsed.hostname or "") in LOOPBACK
    except ValueError:
        return False


def _host(scope) -> str | None:
    return next((v.decode("latin-1") for k, v in scope.get("headers", []) if k.decode("latin-1").lower() == "host"), None)


class LoopbackHostGuard:
    def __init__(self, app) -> None:
        self.app = app

    async def __call__(self, scope, receive, send) -> None:
        if scope["type"] not in ("http", "websocket") or scope.get(INPROCESS) is True or loopback(_host(scope)):
            await self.app(scope, receive, send)
            return
        if scope["type"] == "websocket":
            await send({"type": "websocket.close", "code": 4403})
            return
        body = json.dumps({"detail": REFUSED}).encode("utf-8")
        await send({"type": "http.response.start", "status": 403, "headers": [(b"content-type", b"application/json"), (b"content-length", str(len(body)).encode())]})
        await send({"type": "http.response.body", "body": body})
