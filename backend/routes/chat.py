import uuid
from datetime import datetime, timezone

from fastapi import APIRouter, Request
from slowapi import Limiter
from slowapi.util import get_remote_address

import history as hist
from agent import get_agent, get_tool_label
from models import ChatRequest, ChatResponse

router = APIRouter()
limiter = Limiter(key_func=get_remote_address)

SAFE_ERRORS = {
    "429":               "The service is currently busy. Please try again in a moment.",
    "RESOURCE_EXHAUSTED":"The service is currently busy. Please try again in a moment.",
    "timeout":           "The request took too long. Please try a simpler question.",
    "default":           "Something went wrong. Please try again.",
}


def _safe_error(msg: str) -> str:
    for key, friendly in SAFE_ERRORS.items():
        if key in msg:
            return friendly
    return SAFE_ERRORS["default"]


def _extract_tool(steps: list) -> str | None:
    if not steps:
        return None
    try:
        return steps[0][0].tool
    except Exception:
        return None


@router.post("/chat", response_model=ChatResponse)
@limiter.limit("5/minute")
async def chat(request: Request, body: ChatRequest):
    start = datetime.now(timezone.utc)
    query_id = str(uuid.uuid4())[:8]

    try:
        agent_executor = get_agent()
        result = agent_executor.invoke({"input": body.question})
        answer = result.get("output", "")

        if isinstance(answer, list):
            answer = "".join(
                b.get("text", "") if isinstance(b, dict) else str(b)
                for b in answer
            )
        answer = str(answer)

        tool_internal = _extract_tool(result.get("intermediate_steps", []))
        source = get_tool_label(tool_internal)

    except Exception as e:
        answer = _safe_error(str(e))
        source = None

    duration_ms = int((datetime.now(timezone.utc) - start).total_seconds() * 1000)
    timestamp = start.isoformat()

    entry = hist.HistoryEntry(
        query_id=query_id,
        question=body.question,
        answer=answer,
        source=source,
        timestamp=timestamp,
        duration_ms=duration_ms,
    )
    hist.add_entry(entry)

    return ChatResponse(
        answer=answer,
        source=source,
        query_id=query_id,
        timestamp=timestamp,
        duration_ms=duration_ms,
    )
