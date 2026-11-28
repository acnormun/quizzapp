"""Data access for the email outbox (shared app.db)."""

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.email import EmailOutbox
from app.schemas.email import CompletionEmail
from app.utils import utcnow


async def create_outbox(session: AsyncSession, email: CompletionEmail) -> EmailOutbox:
    row = EmailOutbox(
        user_name=email.user_name,
        to_email=email.email,
        quiz_title=email.quiz_title,
        score_percent=email.score_percent,
        correct_answers=email.correct_answers,
        total_questions=email.total_questions,
        performance_message=email.performance_message,
        completed_at=email.completed_at,
        status="sent",
        attempts=1,
        sent_at=utcnow(),
    )
    session.add(row)
    await session.commit()
    await session.refresh(row)
    return row


async def list_outbox(session: AsyncSession) -> list[EmailOutbox]:
    result = await session.execute(select(EmailOutbox).order_by(EmailOutbox.id.desc()))
    return list(result.scalars().all())
