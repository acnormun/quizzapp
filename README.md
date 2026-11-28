# quizzapp

A RESTful quiz API built with **FastAPI + SQLAlchemy (async) + SQLite**.

## Features

- Async, data-oriented pipeline (models → repositories → services → routers).
- Per-user SQLite databases (`data/users/<id>.db`) so attempts are isolated per user.
- Two seeded quizzes (5 questions each) about AI development concepts.
- Users can create and read quizzes, take them (unlimited retakes), and view their own progress/performance.
- The **answer key is never leaked**: `is_correct` stays server-side and is revealed only in the final result.

## Layout

```
app/
├── main.py              # FastAPI app + lifespan (create tables, seed)
├── config.py            # settings + storage layout
├── db/                  # shared engine, per-user engine manager
├── models/              # shared + per-user ORM tables
├── schemas/             # Pydantic request/response models
├── repositories/        # data access only
├── services/            # business logic (grading, progress, seed)
├── routers/             # HTTP endpoints
└── seed/                # mock quiz data
```

## Setup

```bash
py -3.12 -m venv .venv
.venv/Scripts/python.exe -m pip install -r requirements.txt
```

## Run

```bash
.venv/Scripts/python.exe -m uvicorn app.main:app --reload
```

Interactive docs: http://127.0.0.1:8000/docs

Smoke test:

```bash
.venv/Scripts/python.exe scripts/smoke_test.py
```

Unit + integration tests (pytest, uses a fresh temp database):

```bash
.venv/Scripts/python.exe -m pytest -q
```

## Docker

```bash
docker build -t quizzapp .
docker run -p 8000:8000 quizzapp
```

To persist the SQLite data on the host, mount the data directory:

```bash
docker run -p 8000:8000 -v "$(pwd)/data:/app/data" quizzapp
```

## Key endpoints

- `POST /users`, `GET /users`
- `POST /quizzes?user_id=N`, `GET /quizzes`, `GET /quizzes/{id}`
- `POST /quizzes/{id}/attempts?user_id=N` — start
- `POST /quizzes/{id}/attempts/{attempt_id}/submit?user_id=N` — grade + return result
- `GET /users/{id}/attempts`, `GET /users/{id}/attempts/{aid}/result`
- `GET /users/{id}/progress`, `GET /users/{id}/performance`
- `GET /emails/outbox` — inspect the mocked completion notifications

Completion emails are dispatched asynchronously and fault-tolerantly: on submit,
a mocked notification (name, email, quiz title, score %, performance message,
completion timestamp) is recorded in the `emails_outbox` table with retries; an
email failure never breaks the quiz result.
