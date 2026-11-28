"""Quiz schemas."""

from datetime import datetime

from pydantic import BaseModel, ConfigDict

from app.schemas.question import QuestionCreate, QuestionOut


class QuizCreate(BaseModel):
    title: str
    description: str | None = None
    questions: list[QuestionCreate]


class QuizSummary(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    description: str | None
    created_at: datetime


class QuizOut(QuizSummary):
    questions: list[QuestionOut]
