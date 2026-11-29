from fastapi import APIRouter, HTTPException, Request

from app.services import window_key
from app.services.local_host import origin_ok

router = APIRouter(prefix="/api/window", tags=["window"])


@router.post("/key")
def claim_window_key(request: Request) -> dict:
    if window_key.stdout_mode():
        raise HTTPException(404, "Not Found")
    if not origin_ok(request.headers.get("origin"), request.headers.get("host")):
        raise HTTPException(403, "Only the form.ext window on this computer may claim the window key")
    key = window_key.claim()
    if key is None:
        raise HTTPException(409, "Another window already holds this engine's window key; use that window, or restart form.ext")
    return {"key": key}


@router.get("")
def window_state() -> dict:
    return {"packaged": window_key.stdout_mode(), "claimed": window_key.STATE["claimed"], "secondClaim": window_key.STATE["secondClaim"]}
