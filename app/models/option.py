"""Answer option, stored in the shared app.db.

``is_correct`` is kept in the database so the grading service can score an
attempt, but it is deliberately omitted from every public response schema.
"""

from sqlalchemy import Boolean, ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import BaseShared


class Option(BaseShared):
    __tablename__ = "options"

    id: Mapped[int] = mapped_column(primary_key=True)
    question_id: Mapped[int] = mapped_column(
        ForeignKey("questions.id", ondelete="CASCADE"), nullable=False, index=True
    )
    text: Mapped[str] = mapped_column(String(1000), nullable=False)
    is_correct: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    order_index: Mapped[int] = mapped_column(nullable=False, default=0)

    question: Mapped["Question"] = relationship(back_populates="options")
