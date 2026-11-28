"""Declarative bases.

Two independent metadata registries are used on purpose:

- ``BaseShared`` maps tables stored in the shared ``app.db``.
- ``BaseUser`` maps tables stored in each per-user ``<id>.db``.

Keeping them separate means ``create_all`` for a user DB never touches the
shared catalog, and vice-versa.
"""

from sqlalchemy.orm import DeclarativeBase


class BaseShared(DeclarativeBase):
    """Base for the shared app.db (users, quizzes, questions, options)."""


class BaseUser(DeclarativeBase):
    """Base for each per-user db (quiz_attempts, attempt_answers)."""
