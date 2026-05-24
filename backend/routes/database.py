from pathlib import Path

from fastapi import APIRouter, Request, HTTPException
from slowapi import Limiter
from slowapi.util import get_remote_address
from sqlalchemy import create_engine, text as sa_text, inspect

from models import SQLQueryRequest, SQLQueryResponse

router = APIRouter(prefix="/db")
limiter = Limiter(key_func=get_remote_address)

_DB_PATH = Path(__file__).parent.parent.parent / "data" / "combined.db"
_engine = create_engine(f"sqlite:///{_DB_PATH}")

_ALLOWED_TABLES = None


def _get_allowed_tables() -> set[str]:
    global _ALLOWED_TABLES
    if _ALLOWED_TABLES is None:
        inspector = inspect(_engine)
        _ALLOWED_TABLES = set(inspector.get_table_names())
    return _ALLOWED_TABLES


@router.get("/tables")
@limiter.limit("30/minute")
async def get_tables(request: Request) -> list[str]:
    return sorted(_get_allowed_tables())


@router.get("/users")
@limiter.limit("30/minute")
async def get_users(request: Request, status: str | None = None):
    sql = "SELECT id, name, email, status FROM users"
    params = {}
    if status in ("active", "inactive"):
        sql += " WHERE status = :status"
        params["status"] = status
    sql += " ORDER BY id"
    try:
        with _engine.connect() as conn:
            result = conn.execute(sa_text(sql), params)
            rows = result.fetchall()
            cols = list(result.keys())
            return [dict(zip(cols, row)) for row in rows]
    except Exception:
        raise HTTPException(status_code=500, detail="Could not retrieve data. Please try again.")


@router.post("/query", response_model=SQLQueryResponse)
@limiter.limit("30/minute")
async def run_query(request: Request, body: SQLQueryRequest):
    sql = body.sql.strip()

    if not sql.upper().startswith("SELECT"):
        raise HTTPException(status_code=400, detail="Only SELECT queries are allowed.")

    forbidden = ["DROP", "DELETE", "INSERT", "UPDATE", "ALTER", "CREATE", "TRUNCATE"]
    if any(kw in sql.upper() for kw in forbidden):
        raise HTTPException(status_code=400, detail="Only SELECT queries are allowed.")

    try:
        with _engine.connect() as conn:
            result = conn.execute(sa_text(sql))
            rows = result.fetchall()
            cols = list(result.keys())
            return SQLQueryResponse(
                columns=cols,
                rows=[list(row) for row in rows],
                row_count=len(rows),
            )
    except Exception:
        raise HTTPException(status_code=500, detail="Could not retrieve data. Please try again.")
