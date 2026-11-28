"""Email outbox endpoints (inspection of mocked notifications)."""

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_session
from app.repositories import email_repo
from app.schemas.email import EmailOutboxOut

router = APIRouter(tags=["emails"])


@router.get("/emails/outbox", response_model=list[EmailOutboxOut])
async def list_outbox(session: AsyncSession = Depends(get_session)):
    return await email_repo.list_outbox(session)
