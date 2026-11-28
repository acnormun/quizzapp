"""Attempt schemas."""

from datetime import datetime

from pydantic import BaseModel, ConfigDict

from app.schemas.quiz import QuizOut


class AnswerSubmit(BaseModel):
    question_id: int
    selected_option_id: int | None = None


class SubmitRequest(BaseModel):
    answers: list[AnswerSubmit]


class AttemptStartOut(BaseModel):
    attempt_id: int
    quiz: QuizOut


class ResultAnswerOut(BaseModel):
    question_id: int
    question_text: str
    selected_option_id: int | None
    selected_text: str | None
    correct_option_id: int
    correct_text: str
    is_correct: bool


class ResultOut(BaseModel):
    attempt_id: int
    quiz_id: int
    score: int
    total_questions: int
    percentage: float
    answers: list[ResultAnswerOut]


class AttemptSummary(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    quiz_id: int
    status: str
    score: int | None
    total_questions: int
    started_at: datetime
    completed_at: datetime | None
