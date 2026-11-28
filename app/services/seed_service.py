"""Idempotent startup seeding of the two mock quizzes."""

from app.db.engine import SharedSession
from app.repositories import quiz_repo, user_repo
from app.schemas.option import OptionCreate
from app.schemas.question import QuestionCreate
from app.schemas.quiz import QuizCreate
from app.seed.seed_data import SEED_QUIZZES, SEED_USER


def _to_quiz_create(raw: dict) -> QuizCreate:
    questions = [
        QuestionCreate(
            text=q["text"],
            order_index=i,
            options=[
                OptionCreate(text=o["text"], is_correct=o["is_correct"], order_index=j)
                for j, o in enumerate(q["options"])
            ],
        )
        for i, q in enumerate(raw["questions"])
    ]
    return QuizCreate(title=raw["title"], description=raw["description"], questions=questions)


async def seed_all() -> None:
    async with SharedSession() as session:
        user = await user_repo.get_by_username(session, SEED_USER["username"])
        if user is None:
            user = await user_repo.create_user(session, SEED_USER["username"], SEED_USER["email"])

        existing = await quiz_repo.list_quizzes(session)
        if not existing:
            for raw in SEED_QUIZZES:
                await quiz_repo.create_quiz(
                    session,
                    raw["title"],
                    raw["description"],
                    user.id,
                    _to_quiz_create(raw).questions,
                )
