"""Business logic for creating and reading quizzes."""

from sqlalchemy.ext.asyncio import AsyncSession

from app.repositories import quiz_repo
from app.schemas.quiz import QuizCreate, QuizOut, QuizSummary


async def create_quiz(session: AsyncSession, payload: QuizCreate, user_id: int) -> QuizOut:
    quiz = await quiz_repo.create_quiz(
        session, payload.title, payload.description, user_id, payload.questions
    )
    return QuizOut.model_validate(quiz)


async def list_quizzes(session: AsyncSession) -> list[QuizSummary]:
    quizzes = await quiz_repo.list_quizzes(session)
    return [QuizSummary.model_validate(q) for q in quizzes]


async def get_quiz(session: AsyncSession, quiz_id: int) -> QuizOut | None:
    quiz = await quiz_repo.get_quiz(session, quiz_id)
    return QuizOut.model_validate(quiz) if quiz else None
