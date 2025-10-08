from __future__ import annotations
import csv
from io import StringIO
from sqlalchemy.orm import Session
from app.models.quiz import CourseSession, Response

def export_session_csv(session_id: int, db: Session) -> str:
    cs = db.get(CourseSession, session_id)
    if not cs:
        raise ValueError("session not found")
    out = StringIO()
    writer = csv.writer(out)
    writer.writerow([
        "student_name","question_index","choice_label","is_correct","score_awarded","answered_at_ms"
    ])
    for r in cs.responses:
        choice = next(c for c in r.question.choices if c.id == r.choice_id)
        writer.writerow([
            r.student.display_name,
            r.question.index,
            choice.label,
            r.is_correct,
            r.score_awarded,
            r.answered_at_ms,
        ])
    return out.getvalue()
