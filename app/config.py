"""Application configuration and filesystem layout.

Storage is split in two:

- ``data/app.db``      — shared, read-mostly reference data (users, quizzes, questions, options).
- ``data/users/<id>.db`` — one SQLite database per user, holding that user's attempts only.
"""

from pathlib import Path

from pydantic_settings import BaseSettings

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
USERS_DIR = DATA_DIR / "users"


class Settings(BaseSettings):
    data_dir: Path = DATA_DIR
    users_dir: Path = USERS_DIR
    shared_db_path: Path = DATA_DIR / "app.db"

    # Per-user engine cache policy.
    engine_cache_size: int = 128
    engine_idle_ttl_seconds: int = 300

    # Mock email notification settings.
    email_from: str = "no-reply@quizzapp.local"
    email_max_retries: int = 3
    email_retry_delay_seconds: float = 0.5

    @property
    def shared_db_url(self) -> str:
        return f"sqlite+aiosqlite:///{self.shared_db_path.as_posix()}"

    def user_db_url(self, user_id: int) -> str:
        path = (self.users_dir / f"{user_id}.db").as_posix()
        return f"sqlite+aiosqlite:///{path}"


settings = Settings()
