"""Unit tests for the scoring logic (pure functions, no database)."""

from app.models.option import Option
from app.models.question import Question
from app.models.quiz import Quiz
from app.models.user_models.answer import AttemptAnswer
from app.models.user_models.attempt import QuizAttempt
from app.services.grading_service import (
    _build_result,
    _correct_option,
    compute_score,
    grade_answers,
)


def _opt(oid: int, text: str, correct: bool) -> Option:
    o = Option(text=text, is_correct=correct)
    o.id = oid
    return o


def _question(qid: int, text: str, options) -> Question:
    q = Question(text=text)
    q.id = qid
    for i, (t, c) in enumerate(options):
        q.options.append(_opt(qid * 10 + i, t, c))
    return q


def _quiz(questions) -> Quiz:
    quiz = Quiz(title="test")
    quiz.id = 1
    for q in questions:
        quiz.questions.append(q)
    return quiz


def test_correct_option():
    q = _question(1, "Q", [("a", False), ("b", True), ("c", False)])
    assert _correct_option(q).text == "b"


def test_grade_all_correct():
    q1 = _question(1, "Q1", [("w", False), ("r", True)])
    q2 = _question(2, "Q2", [("r", True), ("w", False)])
    quiz = _quiz([q1, q2])
    submitted = {1: q1.options[1].id, 2: q2.options[0].id}
    graded = grade_answers(quiz, submitted)
    assert [g["question_id"] for g in graded] == [1, 2]
    assert all(g["is_correct"] for g in graded)


def test_grade_wrong_and_unanswered():
    q1 = _question(1, "Q1", [("w", False), ("r", True)])
    q2 = _question(2, "Q2", [("r", True), ("w", False)])
    quiz = _quiz([q1, q2])
    # q1 answered wrongly; q2 unanswered (None)
    submitted = {1: q1.options[0].id, 2: None}
    graded = {g["question_id"]: g for g in grade_answers(quiz, submitted)}
    assert graded[1]["is_correct"] is False
    assert graded[2]["selected_option_id"] is None
    assert graded[2]["is_correct"] is False  # unanswered counts as incorrect


def test_compute_score():
    graded = [
        {"is_correct": True},
        {"is_correct": False},
        {"is_correct": True},
    ]
    assert compute_score(graded) == 2


def test_build_result_percentage_and_flags():
    q1 = _question(1, "Q1", [("w", False), ("r", True)])
    q2 = _question(2, "Q2", [("r", True), ("w", False)])
    quiz = _quiz([q1, q2])

    attempt = QuizAttempt()
    attempt.id = 10
    attempt.quiz_id = 1
    attempt.score = 1
    attempt.total_questions = 2

    answers = [
        AttemptAnswer(question_id=1, selected_option_id=q1.options[1].id, is_correct=True),
        AttemptAnswer(question_id=2, selected_option_id=q2.options[1].id, is_correct=False),
    ]

    result = _build_result(quiz, attempt, answers)

    assert result.score == 1
    assert result.total_questions == 2
    assert result.percentage == 50.0
    assert result.answers[0].is_correct is True
    assert result.answers[0].correct_option_id == q1.options[1].id
    assert result.answers[1].is_correct is False
