from __future__ import annotations
from typing import List, Optional
from datetime import datetime
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import String, Integer, ForeignKey, Boolean, UniqueConstraint
from .base import Base, TimestampMixin

class CourseSession(Base, TimestampMixin):
    __tablename__ = "course_sessions"

    id: Mapped[int] = mapped_column(primary_key=True)
    course_code: Mapped[str] = mapped_column(String(32), index=True)
    session_code: Mapped[str] = mapped_column(String(12), unique=True, index=True)
    quiz_id: Mapped[Optional[int]] = mapped_column(ForeignKey("quizzes.id"), nullable=True)
    current_question_index: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    question_opened_at: Mapped[Optional[datetime]]
    question_is_open: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    reveal_correct: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    ended: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)

    students: Mapped[List["Student"]] = relationship(back_populates="session", cascade="all,delete")
    quiz: Mapped[Optional["Quiz"]] = relationship(back_populates="sessions")
    responses: Mapped[List["Response"]] = relationship(back_populates="session", cascade="all,delete")

class Student(Base, TimestampMixin):
    __tablename__ = "students"
    __table_args__ = (
        UniqueConstraint("session_id", "display_name", name="uq_student_session_name"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    session_id: Mapped[int] = mapped_column(ForeignKey("course_sessions.id", ondelete="CASCADE"))
    display_name: Mapped[str] = mapped_column(String(64))
    avatar_emoji: Mapped[Optional[str]] = mapped_column(String(8), nullable=True)
    total_score: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    total_answer_time_ms: Mapped[int] = mapped_column(Integer, default=0, nullable=False)

    session: Mapped[CourseSession] = relationship(back_populates="students")
    responses: Mapped[List["Response"]] = relationship(back_populates="student", cascade="all,delete")

class Quiz(Base, TimestampMixin):
    __tablename__ = "quizzes"

    id: Mapped[int] = mapped_column(primary_key=True)
    slug: Mapped[str] = mapped_column(String(64), unique=True, index=True)
    title: Mapped[str] = mapped_column(String(200))
    description: Mapped[Optional[str]]

    questions: Mapped[List["Question"]] = relationship(back_populates="quiz", cascade="all,delete-orphan")
    sessions: Mapped[List[CourseSession]] = relationship(back_populates="quiz")

class Question(Base, TimestampMixin):
    __tablename__ = "questions"

    id: Mapped[int] = mapped_column(primary_key=True)
    quiz_id: Mapped[int] = mapped_column(ForeignKey("quizzes.id", ondelete="CASCADE"))
    index: Mapped[int] = mapped_column(Integer)  # order in quiz
    prompt: Mapped[str]
    code: Mapped[Optional[str]]
    image_url: Mapped[Optional[str]]
    base_score: Mapped[int] = mapped_column(Integer, default=1000, nullable=False)
    answer_window_seconds: Mapped[int] = mapped_column(Integer, default=25, nullable=False)

    quiz: Mapped[Quiz] = relationship(back_populates="questions")
    choices: Mapped[List["Choice"]] = relationship(back_populates="question", cascade="all,delete-orphan")
    responses: Mapped[List["Response"]] = relationship(back_populates="question", cascade="all,delete")

class Choice(Base, TimestampMixin):
    __tablename__ = "choices"

    id: Mapped[int] = mapped_column(primary_key=True)
    question_id: Mapped[int] = mapped_column(ForeignKey("questions.id", ondelete="CASCADE"))
    label: Mapped[str] = mapped_column(String(1))  # A/B/C/D
    text: Mapped[str]
    is_correct: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)

    question: Mapped[Question] = relationship(back_populates="choices")

class Response(Base, TimestampMixin):
    __tablename__ = "responses"
    __table_args__ = (
        UniqueConstraint("session_id", "student_id", "question_id", name="uq_response_once"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    session_id: Mapped[int] = mapped_column(ForeignKey("course_sessions.id", ondelete="CASCADE"))
    student_id: Mapped[int] = mapped_column(ForeignKey("students.id", ondelete="CASCADE"))
    question_id: Mapped[int] = mapped_column(ForeignKey("questions.id", ondelete="CASCADE"))
    choice_id: Mapped[int] = mapped_column(ForeignKey("choices.id", ondelete="CASCADE"))
    answered_at_ms: Mapped[int] = mapped_column(Integer)  # ms since question open
    score_awarded: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    is_correct: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)

    session: Mapped[CourseSession] = relationship(back_populates="responses")
    student: Mapped[Student] = relationship(back_populates="responses")
    question: Mapped[Question] = relationship(back_populates="responses")
