"""Email outbox (mock transport), stored in the shared app.db.

Instead of calling a real email provider, completed-attempt notifications are
recorded here so they can be inspected. Each row holds every field the
notification needs to collect.
"""

from datetime import datetime

from sqlalchemy import DateTime, Float, Integer, String, func
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import BaseShared


class EmailOutbox(BaseShared):
    __tablename__ = "emails_outbox"

    id: Mapped[int] = mapped_column(primary_key=True)
    user_name: Mapped[str] = mapped_column(String(100), nullable=False)
    to_email: Mapped[str] = mapped_column(String(255), nullable=False)
    quiz_title: Mapped[str] = mapped_column(String(200), nullable=False)
    score_percent: Mapped[float] = mapped_column(Float, nullable=False)
    correct_answers: Mapped[int] = mapped_column(Integer, nullable=False)
    total_questions: Mapped[int] = mapped_column(Integer, nullable=False)
    performance_message: Mapped[str] = mapped_column(String(500), nullable=False)
    completed_at: Mapped[datetime] = mapped_column(DateTime, nullable=False)

    status: Mapped[str] = mapped_column(String(20), nullable=False, default="sent")
    attempts: Mapped[int] = mapped_column(Integer, nullable=False, default=1)
    sent_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), nullable=False)
