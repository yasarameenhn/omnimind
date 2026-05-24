from typing import Optional
from models import HistoryEntry

_history: list[HistoryEntry] = []


def add_entry(entry: HistoryEntry) -> None:
    _history.insert(0, entry)


def get_all() -> list[HistoryEntry]:
    return list(_history)


def clear() -> None:
    _history.clear()
