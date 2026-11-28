"""Progress / performance schemas."""

from datetime import datetime

from pydantic import BaseModel


class PerQuizProgress(BaseModel):
    quiz_id: int
    title: str
    attempts: int
    best_score: int
    average_score: float


class ProgressOut(BaseModel):
    user_id: int
    total_attempts: int
    total_questions: int
    total_correct: int
    overall_accuracy: float
    best_score: int | None
    average_score: float | None
    per_quiz: list[PerQuizProgress]


class WeakQuestion(BaseModel):
    question_id: int
    question_text: str
    attempts: int
    correct: int
    accuracy: float


class TrendPoint(BaseModel):
    completed_at: datetime
    score: int
    total_questions: int
    percentage: float


class PerformanceOut(BaseModel):
    user_id: int
    weak_questions: list[WeakQuestion]
    trend: list[TrendPoint]
