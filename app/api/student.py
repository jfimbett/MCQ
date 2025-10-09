from __future__ import annotations
from fastapi import APIRouter, Depends, HTTPException, Response as FastResponse
from sqlalchemy.orm import Session
from sqlalchemy import select
from pydantic import BaseModel
from app.core.db import get_session
from app.models.quiz import CourseSession, Student, Question, Choice, Response
from app.services.scoring import compute_score
from app.core.config import get_settings
from datetime import datetime, timezone
from app.services.names import suggest_name
from app.services.export_csv import export_session_csv

router = APIRouter(prefix="/student", tags=["student"])
settings = get_settings()

class JoinIn(BaseModel):
    session_code: str
    name: str
    emoji: str | None = None

class JoinOut(BaseModel):
    student_id: int
    session_id: int

@router.post("/join", response_model=JoinOut)
def join(data: JoinIn, db: Session = Depends(get_session)):
    cs = db.scalar(select(CourseSession).where(CourseSession.session_code == data.session_code))
    if not cs:
        raise HTTPException(404, "Session not found")
    # prevent joining only after session ended; late joiners are allowed
    if cs.ended:
        raise HTTPException(403, "Joining is locked; the quiz has already ended")
    # uniqueness of name in session
    existing = db.scalar(
        select(Student).where(Student.session_id == cs.id, Student.display_name == data.name)
    )
    if existing:
        suggestions = suggest_name(cs.id, data.name, db)
        raise HTTPException(status_code=409, detail={"error": "Name taken", "suggestions": suggestions})
    student = Student(session=cs, display_name=data.name, avatar_emoji=(data.emoji or None))
    db.add(student)
    db.commit()
    db.refresh(student)
    return JoinOut(student_id=student.id, session_id=cs.id)

class AnswerIn(BaseModel):
    student_id: int
    question_index: int
    choice_label: str
    elapsed_ms: int

@router.post("/answer")
def answer(data: AnswerIn, db: Session = Depends(get_session)):
    student = db.get(Student, data.student_id)
    if not student:
        raise HTTPException(404)
    cs = student.session
    if cs.current_question_index != data.question_index or not cs.question_is_open:
        raise HTTPException(400, "Question not open")
    question = next(q for q in cs.quiz.questions if q.index == data.question_index)  # type: ignore
    choice = next((c for c in question.choices if c.label == data.choice_label), None)
    if not choice:
        raise HTTPException(404, "Choice not found")
    # check existing response
    existing = next((r for r in question.responses if r.student_id == student.id), None)
    if existing:
        # TODO: allow change if config
        raise HTTPException(409, "Already answered")
    is_correct = choice.is_correct
    # compute elapsed using authoritative server open time if present
    elapsed_ms = data.elapsed_ms
    if student.session.question_opened_at:
        opened_at = student.session.question_opened_at
        # Coerce to UTC-aware if stored as naive in DB
        if opened_at.tzinfo is None or opened_at.tzinfo.utcoffset(opened_at) is None:
            opened_at = opened_at.replace(tzinfo=timezone.utc)
        elapsed_ms = int((datetime.now(timezone.utc) - opened_at).total_seconds() * 1000)
    t_seconds = elapsed_ms / 1000.0
    speed_bonus_max = settings.speed_bonus_max
    score_awarded = compute_score(
        question.base_score if is_correct else 0,
        speed_bonus_max if is_correct else 0,  # only bonus on correct answers
        question.answer_window_seconds,
        t_seconds,
    ) if is_correct else 0
    r = Response(
        session=cs,
        student=student,
        question=question,
        choice_id=choice.id,
        answered_at_ms=elapsed_ms,
        score_awarded=score_awarded,
        is_correct=is_correct,
    )
    db.add(r)
    if is_correct:
        student.total_score += score_awarded
    # accumulate time for tie-break regardless of correctness
    student.total_answer_time_ms += elapsed_ms
    db.commit()
    return {"status": "recorded", "correct": is_correct, "score": score_awarded}

class CurrentQuestionOut(BaseModel):
    index: int | None
    question_open: bool

@router.get("/session/{session_code}/current", response_model=CurrentQuestionOut)
def current(session_code: str, db: Session = Depends(get_session)):
    cs = db.scalar(select(CourseSession).where(CourseSession.session_code == session_code))
    if not cs:
        raise HTTPException(404)
    return CurrentQuestionOut(index=cs.current_question_index, question_open=cs.question_is_open)

# --- public minimal question data (choices only) ---
class PublicQuestionOut(BaseModel):
    index: int
    choices: list[dict]
    answer_window_seconds: int

@router.get("/public/session/{session_code}/question/{index}", response_model=PublicQuestionOut)
def public_question(session_code: str, index: int, db: Session = Depends(get_session)):
    cs = db.scalar(select(CourseSession).where(CourseSession.session_code == session_code))
    if not cs or not cs.quiz:
        raise HTTPException(404)
    question = next((q for q in cs.quiz.questions if q.index == index), None)
    if not question:
        raise HTTPException(404)
    return PublicQuestionOut(
        index=index,
        choices=[{"label": c.label, "text": c.text} for c in question.choices],
        answer_window_seconds=question.answer_window_seconds,
    )

# --- student export after session end ---
@router.get("/session/{session_code}/export")
def student_export(session_code: str, db: Session = Depends(get_session)):
    cs = db.scalar(select(CourseSession).where(CourseSession.session_code == session_code))
    if not cs:
        raise HTTPException(404, "Session not found")
    if not cs.ended:
        raise HTTPException(403, "Session not ended yet")
    csv_text = export_session_csv(cs.id, db)
    return FastResponse(
        content=csv_text,
        media_type="text/csv",
        headers={
            "Content-Disposition": f"attachment; filename=session_{cs.session_code}_responses.csv"
        },
    )
