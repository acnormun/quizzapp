"""Quiz endpoints (create + read).

Reading a quiz never exposes ``is_correct`` — the answer key stays server-side.
"""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_session
from app.repositories import user_repo
from app.schemas.quiz import QuizCreate, QuizOut, QuizSummary
from app.services import quiz_service

router = APIRouter(tags=["quizzes"])


@router.post("/quizzes", response_model=QuizOut, status_code=201)
async def create_quiz(
    payload: QuizCreate, user_id: int, session: AsyncSession = Depends(get_session)
):
    if await user_repo.get_user(session, user_id) is None:
        raise HTTPException(status_code=404, detail="user not found")
    return await quiz_service.create_quiz(session, payload, user_id)


@router.get("/quizzes", response_model=list[QuizSummary])
async def list_quizzes(session: AsyncSession = Depends(get_session)):
    return await quiz_service.list_quizzes(session)


@router.get("/quizzes/{quiz_id}", response_model=QuizOut)
async def get_quiz(quiz_id: int, session: AsyncSession = Depends(get_session)):
    quiz = await quiz_service.get_quiz(session, quiz_id)
    if quiz is None:
        raise HTTPException(status_code=404, detail="quiz not found")
    return quiz
