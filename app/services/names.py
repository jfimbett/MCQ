from __future__ import annotations
from sqlalchemy.orm import Session
from sqlalchemy import select
from app.models.quiz import Student


def suggest_name(session_id: int, desired: str, db: Session, limit: int = 3) -> list[str]:
    existing = {
        r[0]
        for r in db.execute(
            select(Student.display_name).where(Student.session_id == session_id)
        ).all()
    }
    suggestions: list[str] = []
    base = desired
    i = 2
    while len(suggestions) < limit:
        candidate = f"{base}-{i}"
        if candidate not in existing:
            suggestions.append(candidate)
        i += 1
    return suggestions
