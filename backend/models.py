from pydantic import BaseModel
from typing import Optional


class ChatRequest(BaseModel):
    question: str


class ChatResponse(BaseModel):
    answer: str
    source: Optional[str] = None
    query_id: str
    timestamp: str
    duration_ms: int


class HistoryEntry(BaseModel):
    query_id: str
    question: str
    answer: str
    source: Optional[str] = None
    timestamp: str
    duration_ms: int


class ToolInfo(BaseModel):
    name: str
    description: str


class SQLQueryRequest(BaseModel):
    sql: str


class SQLQueryResponse(BaseModel):
    columns: list[str]
    rows: list[list]
    row_count: int
