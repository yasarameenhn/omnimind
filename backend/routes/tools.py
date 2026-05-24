from fastapi import APIRouter, Request
from slowapi import Limiter
from slowapi.util import get_remote_address

from agent import get_active_tools, TOOL_LABELS
from models import ToolInfo

router = APIRouter()
limiter = Limiter(key_func=get_remote_address)


@router.get("/tools", response_model=list[ToolInfo])
@limiter.limit("30/minute")
async def get_tools(request: Request):
    tools = get_active_tools()
    return [
        ToolInfo(
            name=TOOL_LABELS.get(t.name, t.name),
            description=t.description,
        )
        for t in tools
    ]
