from fastapi import APIRouter, Body, HTTPException, Request
from starlette.concurrency import run_in_threadpool

from app.services import consent, formslot, window_key

router = APIRouter(prefix="/api/formslot", tags=["formslot"])


@router.get("")
async def status() -> dict:
    return await run_in_threadpool(formslot.status)


@router.post("/call")
async def call(request: Request, body: dict = Body(...)) -> dict:
    if not window_key.valid(request.headers.get(window_key.HEADER)):
        raise HTTPException(403, window_key.REFUSED)
    if consent.access() == "blocked":
        raise HTTPException(403, consent.BLOCKED_TAB)
    args = body.get("arguments") if isinstance(body.get("arguments"), dict) else {}
    try:
        return await run_in_threadpool(formslot.call, str(body.get("name") or ""), args)
    except (formslot.FormSlotError, OSError) as exc:
        raise HTTPException(502, str(exc)) from None
