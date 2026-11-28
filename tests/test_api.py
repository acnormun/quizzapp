"""Integration tests for the API (scoring end-to-end, isolation, answer-key safety)."""

import time

QUIZ_PAYLOAD = {
    "title": "Scoring test quiz",
    "description": "unit test",
    "questions": [
        {
            "text": "What is 1+1?",
            "options": [
                {"text": "one", "is_correct": False},
                {"text": "two", "is_correct": True},
                {"text": "three", "is_correct": False},
            ],
        },
        {
            "text": "Capital of France?",
            "options": [
                {"text": "Paris", "is_correct": True},
                {"text": "London", "is_correct": False},
            ],
        },
        {
            "text": "Which is a color?",
            "options": [
                {"text": "apple", "is_correct": False},
                {"text": "car", "is_correct": False},
                {"text": "blue", "is_correct": True},
            ],
        },
    ],
}


def create_quiz(client, user_id: int, title: str = "Scoring test quiz") -> dict:
    payload = dict(QUIZ_PAYLOAD, title=title)
    r = client.post("/quizzes", params={"user_id": user_id}, json=payload)
    assert r.status_code == 201, r.text
    return r.json()


def build_answers(quiz_out: dict, choose_correct: bool = True) -> list[dict]:
    """Map each question to a correct (or wrong) option id, matching by text."""
    answers = []
    for pq in QUIZ_PAYLOAD["questions"]:
        q = next(q for q in quiz_out["questions"] if q["text"] == pq["text"])
        correct_text = next(o["text"] for o in pq["options"] if o["is_correct"])
        if choose_correct:
            opt = next(o for o in q["options"] if o["text"] == correct_text)
        else:
            opt = next(o for o in q["options"] if o["text"] != correct_text)
        answers.append({"question_id": q["id"], "selected_option_id": opt["id"]})
    return answers


def test_seeded_quizzes(client):
    quizzes = client.get("/quizzes").json()
    titles = {q["title"] for q in quizzes}
    assert "LLM & Prompt Engineering" in titles
    assert "MLOps & Model Deployment" in titles
    for q in quizzes:
        detail = client.get(f"/quizzes/{q['id']}").json()
        assert len(detail["questions"]) == 5
        for question in detail["questions"]:
            assert len(question["options"]) == 4


def test_answer_key_not_leaked(client, create_user):
    quizzes = client.get("/quizzes").json()
    qid = quizzes[0]["id"]

    detail = client.get(f"/quizzes/{qid}").json()
    for q in detail["questions"]:
        for o in q["options"]:
            assert "is_correct" not in o
            assert "correct_option_id" not in o

    uid = create_user("leak_user", "leak@example.com")
    start = client.post(f"/quizzes/{qid}/attempts", params={"user_id": uid}).json()
    for q in start["quiz"]["questions"]:
        for o in q["options"]:
            assert "is_correct" not in o


def test_full_scoring_correct(client, create_user):
    uid = create_user("score_correct", "c@example.com")
    quiz = create_quiz(client, uid)
    start = client.post(f"/quizzes/{quiz['id']}/attempts", params={"user_id": uid}).json()
    r = client.post(
        f"/quizzes/{quiz['id']}/attempts/{start['attempt_id']}/submit",
        params={"user_id": uid},
        json={"answers": build_answers(quiz, choose_correct=True)},
    )
    assert r.status_code == 200, r.text
    res = r.json()
    assert res["score"] == 3
    assert res["total_questions"] == 3
    assert res["percentage"] == 100.0
    assert all(a["is_correct"] for a in res["answers"])


def test_full_scoring_wrong(client, create_user):
    uid = create_user("score_wrong", "w@example.com")
    quiz = create_quiz(client, uid)
    start = client.post(f"/quizzes/{quiz['id']}/attempts", params={"user_id": uid}).json()
    r = client.post(
        f"/quizzes/{quiz['id']}/attempts/{start['attempt_id']}/submit",
        params={"user_id": uid},
        json={"answers": build_answers(quiz, choose_correct=False)},
    )
    res = r.json()
    assert res["score"] == 0
    assert res["percentage"] == 0.0
    assert all(not a["is_correct"] for a in res["answers"])


def test_partial_scoring(client, create_user):
    uid = create_user("score_partial", "p@example.com")
    quiz = create_quiz(client, uid)
    start = client.post(f"/quizzes/{quiz['id']}/attempts", params={"user_id": uid}).json()
    correct = build_answers(quiz, choose_correct=True)

    answers = []
    for i, pq in enumerate(QUIZ_PAYLOAD["questions"]):
        q = next(q for q in quiz["questions"] if q["text"] == pq["text"])
        if i == 0:
            answers.append(correct[i])
        else:
            wrong_texts = [o["text"] for o in pq["options"] if not o["is_correct"]]
            wrong = next(o for o in q["options"] if o["text"] == wrong_texts[0])
            answers.append({"question_id": q["id"], "selected_option_id": wrong["id"]})

    r = client.post(
        f"/quizzes/{quiz['id']}/attempts/{start['attempt_id']}/submit",
        params={"user_id": uid},
        json={"answers": answers},
    )
    res = r.json()
    assert res["score"] == 1
    assert res["percentage"] == round(1 / 3 * 100, 2)


def test_retake_unlimited(client, create_user):
    uid = create_user("retake_user", "r@example.com")
    quiz = create_quiz(client, uid)
    for _ in range(3):
        start = client.post(f"/quizzes/{quiz['id']}/attempts", params={"user_id": uid}).json()
        client.post(
            f"/quizzes/{quiz['id']}/attempts/{start['attempt_id']}/submit",
            params={"user_id": uid},
            json={"answers": build_answers(quiz, choose_correct=True)},
        )
    assert len(client.get(f"/users/{uid}/attempts").json()) == 3


def test_per_user_isolation(client, create_user):
    ua = create_user("iso_a", "a@example.com")
    ub = create_user("iso_b", "b@example.com")
    quiz = create_quiz(client, ua)
    start = client.post(f"/quizzes/{quiz['id']}/attempts", params={"user_id": ua}).json()
    client.post(
        f"/quizzes/{quiz['id']}/attempts/{start['attempt_id']}/submit",
        params={"user_id": ua},
        json={"answers": build_answers(quiz, choose_correct=True)},
    )
    assert client.get(f"/users/{ub}/attempts").json() == []
    assert len(client.get(f"/users/{ua}/attempts").json()) == 1


def test_async_email_recorded(client, create_user):
    uid = create_user("mail_user", "mail@example.com")
    quiz = create_quiz(client, uid)
    before = len(client.get("/emails/outbox").json())
    start = client.post(f"/quizzes/{quiz['id']}/attempts", params={"user_id": uid}).json()
    client.post(
        f"/quizzes/{quiz['id']}/attempts/{start['attempt_id']}/submit",
        params={"user_id": uid},
        json={"answers": build_answers(quiz, choose_correct=True)},
    )

    deadline = time.time() + 3.0
    count = before
    while time.time() < deadline:
        count = len(client.get("/emails/outbox").json())
        if count > before:
            break
        time.sleep(0.1)
    assert count > before


def test_progress_accuracy(client, create_user):
    uid = create_user("prog_user", "prog@example.com")
    quiz = create_quiz(client, uid)
    for choose in (True, False):
        start = client.post(f"/quizzes/{quiz['id']}/attempts", params={"user_id": uid}).json()
        client.post(
            f"/quizzes/{quiz['id']}/attempts/{start['attempt_id']}/submit",
            params={"user_id": uid},
            json={"answers": build_answers(quiz, choose_correct=choose)},
        )
    prog = client.get(f"/users/{uid}/progress").json()
    assert prog["total_attempts"] == 2
    assert prog["overall_accuracy"] == 50.0
    assert prog["best_score"] == 3


def test_validation_errors(client):
    assert client.get("/quizzes/999999").status_code == 404
    assert client.post("/quizzes", params={"user_id": 999999}, json=QUIZ_PAYLOAD).status_code == 404
    r1 = client.post("/users", json={"username": "dup_user", "email": "d1@example.com"})
    assert r1.status_code == 201
    r2 = client.post("/users", json={"username": "dup_user", "email": "d2@example.com"})
    assert r2.status_code == 409
