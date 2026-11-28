"""Attempt, result, progress and performance endpoints.

These read/write the *calling user's own* database (``data/users/<id>.db``),
resolved via ``UserDBManager``.
"""

from contextlib import asynccontextmanager

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from app.db.session import get_session
from app.db.user_db import user_db_manager
from app.repositories import attempt_repo
from app.schemas.attempt import AttemptStartOut, AttemptSummary, ResultOut, SubmitRequest
from app.schemas.progress import PerformanceOut, ProgressOut
from app.schemas.quiz import QuizOut
from app.services import grading_service, progress_service

router = APIRouter(tags=["attempts", "progress"])

_ERROR_STATUS = {
    "attempt_not_found": 404,
    "already_completed": 409,
    "not_completed": 409,
    "quiz_not_found": 404,
}


@asynccontextmanager
async def user_session(user_id: int):
    engine = await user_db_manager.get_engine(user_id)
    maker = async_sessionmaker(engine, expire_on_commit=False, class_=AsyncSession)
    async with maker() as session:
        yield session


@router.post("/quizzes/{quiz_id}/attempts", response_model=AttemptStartOut, status_code=201)
async def start_attempt(quiz_id: int, user_id: int, shared: AsyncSession = Depends(get_session)):
    async with user_session(user_id) as us:
        result = await grading_service.start_attempt(shared, us, user_id, quiz_id)
    if result is None:
        raise HTTPException(status_code=404, detail="quiz not found")
    attempt, quiz = result
    return AttemptStartOut(attempt_id=attempt.id, quiz=QuizOut.model_validate(quiz))


@router.post(
    "/quizzes/{quiz_id}/attempts/{attempt_id}/submit", response_model=ResultOut
)
async def submit_attempt(
    quiz_id: int,
    attempt_id: int,
    payload: SubmitRequest,
    user_id: int,
    shared: AsyncSession = Depends(get_session),
):
    async with user_session(user_id) as us:
        result, error = await grading_service.submit_attempt(
            shared, us, user_id, quiz_id, attempt_id, payload
        )
    if error:
        raise HTTPException(status_code=_ERROR_STATUS.get(error, 400), detail=error)
    return result


@router.get("/users/{user_id}/attempts", response_model=list[AttemptSummary])
async def list_attempts(user_id: int):
    async with user_session(user_id) as us:
        attempts = await attempt_repo.list_attempts(us, user_id)
        return [AttemptSummary.model_validate(a) for a in attempts]


@router.get("/users/{user_id}/attempts/{attempt_id}/result", response_model=ResultOut)
async def get_result(user_id: int, attempt_id: int, shared: AsyncSession = Depends(get_session)):
    async with user_session(user_id) as us:
        result, error = await grading_service.get_result(shared, us, user_id, attempt_id)
    if error:
        raise HTTPException(status_code=_ERROR_STATUS.get(error, 400), detail=error)
    return result


@router.get("/users/{user_id}/progress", response_model=ProgressOut)
async def get_progress(user_id: int, shared: AsyncSession = Depends(get_session)):
    async with user_session(user_id) as us:
        return await progress_service.get_progress(shared, us, user_id)


@router.get("/users/{user_id}/performance", response_model=PerformanceOut)
async def get_performance(user_id: int, shared: AsyncSession = Depends(get_session)):
    async with user_session(user_id) as us:
        return await progress_service.get_performance(shared, us, user_id)
