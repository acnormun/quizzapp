"""Email notification schemas."""

from datetime import datetime

from pydantic import BaseModel, ConfigDict


class CompletionEmail(BaseModel):
    user_name: str
    email: str
    quiz_title: str
    score_percent: float
    correct_answers: int
    total_questions: int
    performance_message: str
    completed_at: datetime


class EmailOutboxOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    user_name: str
    to_email: str
    quiz_title: str
    score_percent: float
    correct_answers: int
    total_questions: int
    performance_message: str
    completed_at: datetime
    status: str
    attempts: int
    sent_at: datetime | None
    created_at: datetime
