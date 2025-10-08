from __future__ import annotations
from pathlib import Path
from typing import List, Optional
import yaml
import json
from pydantic import BaseModel, Field, validator

QUIZ_DIR = Path(__file__).resolve().parent.parent.parent / "quizzes"

class ChoiceIn(BaseModel):
    label: str
    text: str
    is_correct: bool = False

    @validator("label")
    def label_one_char(cls, v: str):  # noqa: D401
        if len(v) != 1:
            raise ValueError("label must be single character like A")
        return v.upper()

class QuestionIn(BaseModel):
    prompt: str
    code: Optional[str] = None
    image: Optional[str] = None
    base_score: int = 1000
    answer_window_seconds: int = 25
    choices: List[ChoiceIn]

    @validator("choices")
    def at_least_two(cls, v):  # noqa: D401
        if len(v) < 2:
            raise ValueError("Need at least two choices")
        labels = {c.label for c in v}
        if len(labels) != len(v):
            raise ValueError("Duplicate choice labels")
        if not any(c.is_correct for c in v):
            raise ValueError("At least one correct choice required")
        return v

class QuizIn(BaseModel):
    slug: str
    title: str
    description: Optional[str] = None
    questions: List[QuestionIn]

    @validator("questions")
    def non_empty(cls, v):  # noqa: D401
        if not v:
            raise ValueError("Quiz must have questions")
        return v

class QuizLoader:
    def __init__(self, directory: Path | None = None):
        self.directory = directory or QUIZ_DIR

    def list_quiz_files(self) -> List[Path]:
        return sorted([p for p in self.directory.glob("*.*") if p.suffix.lower() in {".yml", ".yaml", ".json"}])

    def load(self, filename: str) -> QuizIn:
        path = self.directory / filename
        if not path.exists():
            raise FileNotFoundError(path)
        data = self._read_file(path)
        return QuizIn(**data)

    def _read_file(self, path: Path):
        if path.suffix.lower() in {".yml", ".yaml"}:
            return yaml.safe_load(path.read_text(encoding="utf-8"))
        if path.suffix.lower() == ".json":
            return json.loads(path.read_text(encoding="utf-8"))
        raise ValueError("Unsupported file type")

loader = QuizLoader()
