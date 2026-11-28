"""Completion email notifications (mocked, async, fault-tolerant).

The "send" is mocked: instead of calling a real email provider we record the
notification in the ``emails_outbox`` table. Delivery is dispatched in the
background via ``asyncio.create_task`` (fire-and-forget) and is fault-tolerant —
it retries with backoff and never raises, so an email failure can never break
the quiz completion flow.
"""

import asyncio
import logging

from app.config import settings
from app.db.engine import SharedSession
from app.repositories import email_repo
from app.schemas.email import CompletionEmail

logger = logging.getLogger("quizzapp.email")


def performance_message(score_percent: float) -> str:
    if score_percent >= 90:
        return "Excellent! Outstanding performance — keep it up."
    if score_percent >= 75:
        return "Great job! You're performing well."
    if score_percent >= 50:
        return "Good effort. A bit more practice and you'll ace it."
    return "Keep practicing — review the material and try again."


async def send_completion_email(email: CompletionEmail) -> bool:
    """Record a completion notification in the outbox (mock send).

    Opens its own session (safe to run as a background task) and is
    fault-tolerant: retries with backoff and never raises.
    Returns True if the email was recorded, False otherwise.
    """
    if not email.email:
        logger.warning("Skipping completion email for %r: no email address", email.user_name)
        return False

    max_retries = settings.email_max_retries
    for attempt in range(1, max_retries + 1):
        try:
            async with SharedSession() as session:
                await email_repo.create_outbox(session, email)
            logger.info(
                "Mock email recorded for %s: '%s' — %.2f%% (%d/%d)",
                email.email,
                email.quiz_title,
                email.score_percent,
                email.correct_answers,
                email.total_questions,
            )
            return True
        except Exception as exc:  # noqa: BLE001
            logger.warning(
                "Email attempt %d/%d failed for %s: %s",
                attempt,
                max_retries,
                email.email,
                exc,
            )
            if attempt < max_retries:
                await asyncio.sleep(settings.email_retry_delay_seconds * attempt)

    logger.error("Email permanently failed for %s", email.email)
    return False


def dispatch_completion_email(email: CompletionEmail) -> None:
    """Schedule delivery in the background (fire-and-forget). Never raises."""
    try:
        asyncio.create_task(send_completion_email(email))
    except Exception as exc:  # noqa: BLE001
        logger.exception("Failed to schedule completion email: %s", exc)
