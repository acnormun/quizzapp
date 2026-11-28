"""Progress and performance calculation from completed attempts."""

from sqlalchemy.ext.asyncio import AsyncSession

from app.repositories import attempt_repo, quiz_repo
from app.schemas.progress import (
    PerQuizProgress,
    PerformanceOut,
    ProgressOut,
    TrendPoint,
    WeakQuestion,
)


async def get_progress(
    shared: AsyncSession, user_session: AsyncSession, user_id: int
) -> ProgressOut:
    attempts = await attempt_repo.list_attempts(user_session, user_id)
    completed = [a for a in attempts if a.status == "completed" and a.score is not None]

    total_attempts = len(completed)
    total_questions = sum(a.total_questions for a in completed)
    total_correct = sum(a.score for a in completed)
    overall = round(total_correct / total_questions * 100, 2) if total_questions else 0.0
    best = max((a.score for a in completed), default=None)
    average = round(total_correct / total_attempts, 2) if total_attempts else None

    per_quiz_map: dict[int, dict] = {}
    for a in completed:
        per_quiz_map.setdefault(a.quiz_id, {"scores": []})["scores"].append(a.score)

    quiz_ids = list(per_quiz_map.keys())
    titles = await quiz_repo.get_quiz_titles(shared, quiz_ids)

    per_quiz = [
        PerQuizProgress(
            quiz_id=qid,
            title=titles.get(qid, "unknown"),
            attempts=len(d["scores"]),
            best_score=max(d["scores"]),
            average_score=round(sum(d["scores"]) / len(d["scores"]), 2),
        )
        for qid, d in per_quiz_map.items()
    ]
    per_quiz.sort(key=lambda p: p.quiz_id)

    return ProgressOut(
        user_id=user_id,
        total_attempts=total_attempts,
        total_questions=total_questions,
        total_correct=total_correct,
        overall_accuracy=overall,
        best_score=best,
        average_score=average,
        per_quiz=per_quiz,
    )


async def get_performance(
    shared: AsyncSession, user_session: AsyncSession, user_id: int
) -> PerformanceOut:
    attempts = await attempt_repo.list_attempts(user_session, user_id)
    completed = [
        a
        for a in attempts
        if a.status == "completed" and a.score is not None and a.completed_at is not None
    ]

    trend = [
        TrendPoint(
            completed_at=a.completed_at,
            score=a.score,
            total_questions=a.total_questions,
            percentage=round(a.score / a.total_questions * 100, 2) if a.total_questions else 0.0,
        )
        for a in sorted(completed, key=lambda x: x.completed_at)
    ]

    qid_stats: dict[int, list[int]] = {}  # question_id -> [correct, total]
    for a in completed:
        for ans in await attempt_repo.list_answers(user_session, a.id):
            c, t = qid_stats.get(ans.question_id, [0, 0])
            qid_stats[ans.question_id] = [c + (1 if ans.is_correct else 0), t + 1]

    question_ids = list(qid_stats.keys())
    texts = await quiz_repo.get_question_texts(shared, question_ids)

    weak = [
        WeakQuestion(
            question_id=qid,
            question_text=texts.get(qid, "unknown"),
            attempts=t,
            correct=c,
            accuracy=round(c / t * 100, 2) if t else 0.0,
        )
        for qid, (c, t) in qid_stats.items()
    ]
    weak.sort(key=lambda w: w.accuracy)

    return PerformanceOut(user_id=user_id, weak_questions=weak, trend=trend)
