"""Settings › Your data › Delete everything: every M17 row about one student goes.

The tables are found from the schema, not listed by hand, so a table added later is erased with the rest: a table
with a ``candidate_id`` column is erased by it, and a table that only points at a student's answer, round or drill
sitting is erased through that key. Children go before their parents, so it holds on PostgreSQL as well as SQLite.
"""
from __future__ import annotations

from sqlalchemy import Table, delete, or_, select
from sqlmodel import Session, SQLModel

from . import tables  # noqa: F401 - registers every table

PREFIX = "m17_"


def _ours() -> list[Table]:
    return [t for t in SQLModel.metadata.sorted_tables if t.name.startswith(PREFIX)]


def erase(db: Session, candidate_id: str) -> dict[str, int]:
    ours = _ours()
    by_name = {t.name: t for t in ours}
    # The student's own parent rows, found before anything is deleted.
    owned: dict[str, list] = {}
    for t in ours:
        if "candidate_id" in t.c and "id" in t.c:
            owned[t.name] = list(db.exec(select(t.c.id).where(t.c.candidate_id == candidate_id)).scalars())
    deleted: dict[str, int] = {}
    for t in reversed(ours):                       # children first
        clauses = []
        if "candidate_id" in t.c:
            clauses.append(t.c.candidate_id == candidate_id)
        for column in t.c:
            for fk in column.foreign_keys:
                parent = fk.column.table.name
                if parent in by_name and owned.get(parent):
                    clauses.append(column.in_(owned[parent]))
        if not clauses:
            continue
        result = db.exec(delete(t).where(or_(*clauses)))
        if result.rowcount:
            deleted[t.name] = result.rowcount
    db.commit()
    return deleted
