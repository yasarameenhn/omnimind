from fastapi import APIRouter, Request
from slowapi import Limiter
from slowapi.util import get_remote_address

import history as hist
from models import HistoryEntry

router = APIRouter()
limiter = Limiter(key_func=get_remote_address)


@router.get("/history", response_model=list[HistoryEntry])
@limiter.limit("30/minute")
async def get_history(request: Request):
    return hist.get_all()
