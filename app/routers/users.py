"""User endpoints."""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_session
from app.repositories import user_repo
from app.schemas.user import UserCreate, UserOut

router = APIRouter(tags=["users"])


@router.post("/users", response_model=UserOut, status_code=201)
async def create_user(payload: UserCreate, session: AsyncSession = Depends(get_session)):
    existing = await user_repo.get_by_username(session, payload.username)
    if existing is not None:
        raise HTTPException(status_code=409, detail="username already exists")
    return await user_repo.create_user(session, payload.username, payload.email)


@router.get("/users", response_model=list[UserOut])
async def list_users(session: AsyncSession = Depends(get_session)):
    return await user_repo.list_users(session)
