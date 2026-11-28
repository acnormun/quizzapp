"""Attempt lifecycle + server-side grading.

The answer key never leaves the server: grading reads ``Option.is_correct``
from the shared DB and only the *final* result reveals correctness.
"""

from sqlalchemy.ext.asyncio import AsyncSession

from app.models.quiz import Quiz
from app.models.user_models.answer import AttemptAnswer
from app.models.user_models.attempt import QuizAttempt
from app.repositories import attempt_repo, quiz_repo
from app.schemas.attempt import ResultAnswerOut, ResultOut, SubmitRequest


def _correct_option(question):
    return next(o for o in question.options if o.is_correct)


def _build_result(quiz: Quiz, attempt: QuizAttempt, answers: list[AttemptAnswer]) -> ResultOut:
    answer_map = {a.question_id: a for a in answers}
    result_answers: list[ResultAnswerOut] = []

    for q in quiz.questions:
        correct = _correct_option(q)
        a = answer_map.get(q.id)
        sel = next((o for o in q.options if a and o.id == a.selected_option_id), None)
        result_answers.append(
            ResultAnswerOut(
                question_id=q.id,
                question_text=q.text,
                selected_option_id=a.selected_option_id if a else None,
                selected_text=sel.text if sel else None,
                correct_option_id=correct.id,
                correct_text=correct.text,
                is_correct=a.is_correct if a else False,
            )
        )

    total = attempt.total_questions or len(quiz.questions)
    percentage = round((attempt.score or 0) / total * 100, 2) if total else 0.0
    return ResultOut(
        attempt_id=attempt.id,
        quiz_id=attempt.quiz_id,
        score=attempt.score or 0,
        total_questions=total,
        percentage=percentage,
        answers=result_answers,
    )


async def start_attempt(
    shared: AsyncSession, user_session: AsyncSession, user_id: int, quiz_id: int
):
    """Create an in-progress attempt. Returns (attempt, quiz) or None."""
    quiz = await quiz_repo.get_quiz(shared, quiz_id)
    if not quiz:
        return None
    attempt = await attempt_repo.create_attempt(user_session, user_id, quiz_id, len(quiz.questions))
    return attempt, quiz


async def submit_attempt(
    shared: AsyncSession,
    user_session: AsyncSession,
    user_id: int,
    quiz_id: int,
    attempt_id: int,
    payload: SubmitRequest,
):
    """Grade and complete an attempt. Returns (result, None) or (None, error)."""
    attempt = await attempt_repo.get_attempt(user_session, attempt_id)
    if not attempt or attempt.user_id != user_id or attempt.quiz_id != quiz_id:
        return None, "attempt_not_found"
    if attempt.status == "completed":
        return None, "already_completed"

    quiz = await quiz_repo.get_quiz(shared, quiz_id)
    if not quiz:
        return None, "quiz_not_found"

    submitted = {a.question_id: a.selected_option_id for a in payload.answers}
    graded: list[dict] = []
    for q in quiz.questions:
        sel_id = submitted.get(q.id)
        correct = _correct_option(q)
        is_correct = sel_id is not None and sel_id == correct.id
        graded.append(
            {"question_id": q.id, "selected_option_id": sel_id, "is_correct": is_correct}
        )

    await attempt_repo.add_answers(user_session, attempt_id, graded)
    score = sum(1 for g in graded if g["is_correct"])
    attempt = await attempt_repo.complete_attempt(user_session, attempt, score)

    answers = await attempt_repo.list_answers(user_session, attempt_id)
    return _build_result(quiz, attempt, answers), None


async def get_result(
    shared: AsyncSession, user_session: AsyncSession, user_id: int, attempt_id: int
):
    """Re-fetch the result of a completed attempt. Returns (result, None) or (None, error)."""
    attempt = await attempt_repo.get_attempt(user_session, attempt_id)
    if not attempt or attempt.user_id != user_id:
        return None, "attempt_not_found"
    if attempt.status != "completed":
        return None, "not_completed"

    quiz = await quiz_repo.get_quiz(shared, attempt.quiz_id)
    if not quiz:
        return None, "quiz_not_found"

    answers = await attempt_repo.list_answers(user_session, attempt_id)
    return _build_result(quiz, attempt, answers), None
