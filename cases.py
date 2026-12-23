"""Synthetic tasks for a single day. Times use zero-padded HH:MM."""
from typing import NamedTuple


class Task(NamedTuple):
    id: str
    created: str
    priority: int
    archived: bool


T00 = Task("T00", "08:50", 1, True)
T01 = Task("T01", "09:00", 1, False)
T02 = Task("T02", "09:05", 9, False)

# The board orders by priority; dispatch uses arrival time.
CASES = {
    "oldest": (T01, T02),
    "priority": (T01, T02),
    "archive": (T00, T01),
    "all_archived": (T00,),
    "empty": (),
}
