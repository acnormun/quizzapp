"""Unit tests for the async, fault-tolerant email workflow."""

import asyncio
from contextlib import asynccontextmanager
from datetime import datetime, timezone

from app.config import settings
from app.schemas.email import CompletionEmail
from app.services import email_service


def make_email(email: str = "user@example.com", score: float = 60.0) -> CompletionEmail:
    return CompletionEmail(
        user_name="alice",
        email=email,
        quiz_title="Sample Quiz",
        score_percent=score,
        correct_answers=3,
        total_questions=5,
        performance_message="Good effort",
        completed_at=datetime(2026, 11, 28, 12, 0, 0, tzinfo=timezone.utc),
    )


def _patch_send(monkeypatch):
    """Point the email service at a fake session and fast, deterministic retries."""

    @asynccontextmanager
    async def fake_session():
        yield object()

    monkeypatch.setattr(email_service, "SharedSession", fake_session)
    monkeypatch.setattr(settings, "email_max_retries", 3)
    monkeypatch.setattr(settings, "email_retry_delay_seconds", 0)


def _fake_create(calls: dict, fail_times: int = 0):
    async def fake_create_outbox(session, email):
        calls["n"] += 1
        if calls["n"] <= fail_times:
            raise RuntimeError("boom")

    return fake_create_outbox


def test_send_success(monkeypatch):
    _patch_send(monkeypatch)
    calls = {"n": 0}
    monkeypatch.setattr(email_service.email_repo, "create_outbox", _fake_create(calls))
    result = asyncio.run(email_service.send_completion_email(make_email()))
    assert result is True
    assert calls["n"] == 1


def test_retry_then_succeed(monkeypatch):
    _patch_send(monkeypatch)
    calls = {"n": 0}
    monkeypatch.setattr(
        email_service.email_repo, "create_outbox", _fake_create(calls, fail_times=2)
    )
    result = asyncio.run(email_service.send_completion_email(make_email()))
    assert result is True
    assert calls["n"] == 3  # 2 failures + 1 success


def test_total_failure_never_raises(monkeypatch):
    _patch_send(monkeypatch)
    calls = {"n": 0}
    monkeypatch.setattr(
        email_service.email_repo, "create_outbox", _fake_create(calls, fail_times=99)
    )
    result = asyncio.run(email_service.send_completion_email(make_email()))
    assert result is False
    assert calls["n"] == 3  # exhausted max_retries


def test_skips_when_no_email(monkeypatch):
    _patch_send(monkeypatch)
    calls = {"n": 0}
    monkeypatch.setattr(email_service.email_repo, "create_outbox", _fake_create(calls))
    result = asyncio.run(email_service.send_completion_email(make_email(email="")))
    assert result is False
    assert calls["n"] == 0


def test_dispatch_schedules_send(monkeypatch):
    calls = {"n": 0}

    async def fake_send(email):
        calls["n"] += 1

    monkeypatch.setattr(email_service, "send_completion_email", fake_send)

    async def _inner():
        email_service.dispatch_completion_email(make_email())
        await asyncio.sleep(0.05)  # let the scheduled task run

    asyncio.run(_inner())
    assert calls["n"] == 1
