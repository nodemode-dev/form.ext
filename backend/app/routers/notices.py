from fastapi import APIRouter, HTTPException
from fastapi.responses import PlainTextResponse

from app.services import paths

router = APIRouter(tags=["notices"])
CAP = 16 * 1024 * 1024


@router.get("/api/notices", response_class=PlainTextResponse)
def notices() -> PlainTextResponse:
    try:
        with open(paths.notices_file(), "r", encoding="utf-8") as handle:
            text = handle.read(CAP + 1)
    except OSError:
        raise HTTPException(404, "The third-party notices are not in this build")
    if len(text) > CAP:
        raise HTTPException(500, "The third-party notices file is larger than expected")
    return PlainTextResponse(text, headers={"Cache-Control": "no-store"})
