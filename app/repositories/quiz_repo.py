"""Data access for quizzes (shared app.db)."""

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.option import Option
from app.models.question import Question
from app.models.quiz import Quiz


async def create_quiz(
    session: AsyncSession,
    title: str,
    description: str | None,
    user_id: int,
    questions,
) -> Quiz:
    """Create a quiz with nested questions/options.

    ``questions`` is an iterable of objects exposing ``.text``, ``.order_index``
    and ``.options`` (each with ``.text``, ``.is_correct``, ``.order_index``).
    """
    quiz = Quiz(title=title, description=description, user_id=user_id)
    for q in questions:
        question = Question(text=q.text, order_index=q.order_index)
        for o in q.options:
            question.options.append(
                Option(text=o.text, is_correct=o.is_correct, order_index=o.order_index)
            )
        quiz.questions.append(question)

    session.add(quiz)
    await session.commit()
    return await get_quiz(session, quiz.id)


async def get_quiz(session: AsyncSession, quiz_id: int) -> Quiz | None:
    result = await session.execute(
        select(Quiz)
        .where(Quiz.id == quiz_id)
        .options(selectinload(Quiz.questions).selectinload(Question.options))
    )
    return result.scalar_one_or_none()


async def list_quizzes(session: AsyncSession) -> list[Quiz]:
    result = await session.execute(select(Quiz).order_by(Quiz.id))
    return list(result.scalars().all())


async def get_quiz_titles(session: AsyncSession, quiz_ids) -> dict[int, str]:
    if not quiz_ids:
        return {}
    result = await session.execute(select(Quiz.id, Quiz.title).where(Quiz.id.in_(quiz_ids)))
    return {row[0]: row[1] for row in result.all()}


async def get_question_texts(session: AsyncSession, question_ids) -> dict[int, str]:
    if not question_ids:
        return {}
    result = await session.execute(
        select(Question.id, Question.text).where(Question.id.in_(question_ids))
    )
    return {row[0]: row[1] for row in result.all()}
