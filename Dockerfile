# quizzapp — FastAPI + SQLite (async) quiz API
FROM python:3.12-slim

# Don't write .pyc files; make stdout/stderr unbuffered for readable logs.
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

# Install dependencies first (own layer, cached unless requirements.txt changes).
COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt

# Application code.
COPY app ./app

# SQLite databases live here; keep them in a volume so data survives restarts.
RUN mkdir -p data/users
VOLUME ["/app/data"]

EXPOSE 8000

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
