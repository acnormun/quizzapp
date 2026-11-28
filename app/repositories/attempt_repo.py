"""Data access for attempts (per-user database)."""

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.user_models.answer import AttemptAnswer
from app.models.user_models.attempt import QuizAttempt
from app.repositories.base import commit_and_refresh
from app.utils import utcnow


async def create_attempt(
    session: AsyncSession, user_id: int, quiz_id: int, total_questions: int
) -> QuizAttempt:
    attempt = QuizAttempt(
        user_id=user_id, quiz_id=quiz_id, status="in_progress", total_questions=total_questions
    )
    session.add(attempt)
    await commit_and_refresh(session, attempt)
    return attempt


async def get_attempt(session: AsyncSession, attempt_id: int) -> QuizAttempt | None:
    return await session.get(QuizAttempt, attempt_id)


async def list_attempts(session: AsyncSession, user_id: int) -> list[QuizAttempt]:
    result = await session.execute(
        select(QuizAttempt).where(QuizAttempt.user_id == user_id).order_by(QuizAttempt.id.desc())
    )
    return list(result.scalars().all())


async def list_answers(session: AsyncSession, attempt_id: int) -> list[AttemptAnswer]:
    result = await session.execute(
        select(AttemptAnswer).where(AttemptAnswer.attempt_id == attempt_id)
    )
    return list(result.scalars().all())


async def add_answers(session: AsyncSession, attempt_id: int, graded: list[dict]) -> None:
    for g in graded:
        session.add(
            AttemptAnswer(
                attempt_id=attempt_id,
                question_id=g["question_id"],
                selected_option_id=g["selected_option_id"],
                is_correct=g["is_correct"],
            )
        )


async def complete_attempt(session: AsyncSession, attempt: QuizAttempt, score: int) -> QuizAttempt:
    attempt.status = "completed"
    attempt.score = score
    attempt.completed_at = utcnow()
    await commit_and_refresh(session, attempt)
    return attempt
