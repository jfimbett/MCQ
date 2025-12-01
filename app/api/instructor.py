from __future__ import annotations
from fastapi import APIRouter, Depends, HTTPException, status, Header, Response as FastResponse
from sqlalchemy.orm import Session
from sqlalchemy import select
from app.core.config import get_settings
from app.models.quiz import CourseSession, Quiz, Question, Choice, Response, Student
from app.services.quiz_loader import loader
from app.services.scoring import compute_score
from app.services.export_csv import export_session_csv
from app.core.db import get_session
from pydantic import BaseModel
import random, string, time
from datetime import datetime, timezone

router = APIRouter(prefix="/instructor", tags=["instructor"])

class CreateSessionIn(BaseModel):
    course_code: str

class SessionOut(BaseModel):
    id: int
    session_code: str

class LoadQuizIn(BaseModel):
    filename: str

class OpenQuestionIn(BaseModel):
    index: int

settings = get_settings()

def require_admin(x_admin_key: str | None = Header(default=None)):
    if settings.instructor_admin_key and x_admin_key != settings.instructor_admin_key:
        raise HTTPException(status_code=401, detail="Invalid admin key")
    return True

# --- helpers ---

def generate_session_code(length: int) -> str:
    alphabet = string.ascii_uppercase + string.digits
    return ''.join(random.choice(alphabet) for _ in range(length))

def generate_unique_session_code(db: Session, length: int, max_attempts: int = 5) -> str:
    for _ in range(max_attempts):
        code = generate_session_code(length)
        exists = db.scalar(select(CourseSession).where(CourseSession.session_code == code))
        if not exists:
            return code
    raise HTTPException(500, "Could not generate unique session code")

# --- routes ---
@router.post("/session", response_model=SessionOut, dependencies=[Depends(require_admin)])
def create_session(data: CreateSessionIn, db: Session = Depends(get_session)):
    code = generate_unique_session_code(db, settings.session_code_length)
    cs = CourseSession(course_code=data.course_code, session_code=code)
    db.add(cs)
    db.commit()
    db.refresh(cs)
    return SessionOut(id=cs.id, session_code=cs.session_code)

@router.get("/quizzes", dependencies=[Depends(require_admin)])
def list_quizzes():
    return [p.name for p in loader.list_quiz_files()]

@router.post("/session/{session_id}/load-quiz", dependencies=[Depends(require_admin)])
def load_quiz(session_id: int, data: LoadQuizIn, db: Session = Depends(get_session)):
    q_in = loader.load(data.filename)
    # idempotent by slug
    quiz = db.scalar(select(Quiz).where(Quiz.slug == q_in.slug))
    if not quiz:
        quiz = Quiz(slug=q_in.slug, title=q_in.title, description=q_in.description)
        db.add(quiz)
        db.flush()
        for idx, q in enumerate(q_in.questions):
            question = Question(
                quiz=quiz,
                index=idx,
                prompt=q.prompt,
                code=q.code,
                image_url=q.image,
                base_score=q.base_score,
                answer_window_seconds=q.answer_window_seconds,
            )
            db.add(question)
            # Shuffle choices and reassign labels A, B, C, ... to avoid predictable positions
            chs = list(q.choices)
            random.shuffle(chs)
            labels = list(string.ascii_uppercase)
            for i, ch in enumerate(chs):
                db.add(Choice(question=question, label=labels[i], text=ch.text, is_correct=ch.is_correct))
    # attach to session
    cs = db.get(CourseSession, session_id)
    if not cs:
        raise HTTPException(404)
    cs.quiz = quiz
    db.commit()
    return {"quiz_id": quiz.id, "questions": len(quiz.questions)}

@router.post("/session/{session_id}/open", dependencies=[Depends(require_admin)])
def open_question(session_id: int, data: OpenQuestionIn, db: Session = Depends(get_session)):
    cs = db.get(CourseSession, session_id)
    if not cs or not cs.quiz:
        raise HTTPException(404)
    question = next((q for q in cs.quiz.questions if q.index == data.index), None)
    if not question:
        raise HTTPException(404, "question index not found")
    cs.current_question_index = question.index
    cs.question_is_open = True
    cs.reveal_correct = False
    cs.question_opened_at = datetime.now(timezone.utc)
    db.commit()
    return {"status": "opened", "index": data.index}

@router.get("/session/{session_id}/students", dependencies=[Depends(require_admin)])
def list_students(session_id: int, db: Session = Depends(get_session)):
    cs = db.get(CourseSession, session_id)
    if not cs:
        raise HTTPException(404)
    return [{"id": s.id, "name": s.display_name, "emoji": s.avatar_emoji} for s in sorted(cs.students, key=lambda x: x.display_name.lower())]

@router.get("/session/{session_id}/state", dependencies=[Depends(require_admin)])
def session_state(session_id: int, db: Session = Depends(get_session)):
    cs = db.get(CourseSession, session_id)
    if not cs:
        raise HTTPException(404)
    return {
        "session_id": cs.id,
        "session_code": cs.session_code,
        "current_index": cs.current_question_index,
        "question_open": cs.question_is_open,
        "ended": cs.ended,
    }

class CloseOut(BaseModel):
    index: int
    counts: dict[str, int]
    no_answer: int

@router.post("/session/{session_id}/close", response_model=CloseOut, dependencies=[Depends(require_admin)])
def close_question(session_id: int, db: Session = Depends(get_session)):
    cs = db.get(CourseSession, session_id)
    if not cs or cs.current_question_index is None:
        raise HTTPException(404)
    cs.question_is_open = False
    db.commit()
    # counts
    question = next((q for q in cs.quiz.questions if q.index == cs.current_question_index), None)  # type: ignore
    
    # Filter responses by current session to avoid counting previous sessions
    responses = db.scalars(
        select(Response)
        .where(Response.session_id == session_id)
        .where(Response.question_id == question.id)
    ).all()

    counts: dict[str, int] = {}
    for r in responses:  # type: ignore
        choice = next(c for c in question.choices if c.id == r.choice_id)
        counts[choice.label] = counts.get(choice.label, 0) + 1
    total_students = len(cs.students)
    responded = sum(counts.values())
    no_answer = max(0, total_students - responded)
    return CloseOut(index=cs.current_question_index, counts=counts, no_answer=no_answer)

@router.get("/session/{session_id}/leaderboard", dependencies=[Depends(require_admin)])
def leaderboard(session_id: int, db: Session = Depends(get_session)):
    cs = db.get(CourseSession, session_id)
    if not cs:
        raise HTTPException(404)
    # compute last question
    last_q = None
    if cs.current_question_index is not None and cs.quiz:
        last_q = next((q for q in cs.quiz.questions if q.index == cs.current_question_index), None)
    # top 5 by total_score then by total_answer_time_ms asc
    students = sorted(cs.students, key=lambda s: (-s.total_score, s.total_answer_time_ms))[:5]
    out = []
    for s in students:
        total_correct = sum(1 for r in s.responses if r.is_correct)
        last_time = None
        if last_q:
            lr = next((r for r in s.responses if r.question_id == last_q.id), None)
            last_time = lr.answered_at_ms if lr else None
        out.append({
            "name": s.display_name,
            "emoji": s.avatar_emoji,
            "score": s.total_score,
            "time_ms": s.total_answer_time_ms,
            "correct": total_correct,
            "total_time_ms": s.total_answer_time_ms,
            "last_question_time_ms": last_time,
        })
    return out

@router.get("/session/{session_id}/quiz", dependencies=[Depends(require_admin)])
def quiz_details(session_id: int, db: Session = Depends(get_session)):
    cs = db.get(CourseSession, session_id)
    if not cs or not cs.quiz:
        raise HTTPException(404)
    return {
        "quiz_id": cs.quiz.id,
        "title": cs.quiz.title,
        "questions": [
            {
                "index": q.index,
                "prompt": q.prompt,
                "code": q.code,
                "choices": [
                    {"label": c.label, "text": c.text, "is_correct": c.is_correct}
                    for c in q.choices
                ],
            }
            for q in sorted(cs.quiz.questions, key=lambda x: x.index)
        ],
    }

@router.get("/session/{session_id}/export", dependencies=[Depends(require_admin)])
def export_csv(session_id: int, db: Session = Depends(get_session)):
    csv_text = export_session_csv(session_id, db)
    return FastResponse(
        content=csv_text,
        media_type="text/csv",
        headers={
            "Content-Disposition": f"attachment; filename=session_{session_id}_responses.csv"
        },
    )

@router.post("/session/{session_id}/end", dependencies=[Depends(require_admin)])
def end_session(session_id: int, db: Session = Depends(get_session)):
    cs = db.get(CourseSession, session_id)
    if not cs:
        raise HTTPException(404)
    cs.ended = True
    db.commit()
    return {"status": "ended"}
