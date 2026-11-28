"""End-to-end smoke test exercising the full quiz lifecycle.

Runs the app with an in-memory test client (lifespan is triggered), then:
1. lists seeded quizzes,
2. verifies the answer key is NOT leaked,
3. creates a user, starts an attempt, submits answers, reads the result,
4. checks progress + performance.

Run:  .venv/Scripts/python.exe scripts/smoke_test.py
"""

import sys
import time
from pathlib import Path

# Ensure the project root is importable when this script is run directly.
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from fastapi.testclient import TestClient

from app.main import app


def main() -> None:
    with TestClient(app) as client:
        # 1. Seeded quizzes
        r = client.get("/quizzes")
        r.raise_for_status()
        quizzes = r.json()
        print(f"[1] list quizzes -> {len(quizzes)} found")
        assert len(quizzes) >= 2, "expected at least 2 seeded quizzes"

        quiz_id = quizzes[0]["id"]

        # 2. Answer key must never leak via quiz reading
        r = client.get(f"/quizzes/{quiz_id}")
        r.raise_for_status()
        detail = r.json()
        assert "is_correct" not in detail["questions"][0]["options"][0], "ANSWER KEY LEAKED!"
        print("[2] quiz detail OK — no is_correct in options")

        # 3. Create a user (tolerate a previous run)
        r = client.post("/users", json={"username": "smoke_user", "email": "smoke@example.com"})
        if r.status_code == 409:
            users = client.get("/users").json()
            user_id = next(u["id"] for u in users if u["username"] == "smoke_user")
        else:
            r.raise_for_status()
            user_id = r.json()["id"]
        print(f"[3] user id={user_id}")

        # 4. Start an attempt
        r = client.post(f"/quizzes/{quiz_id}/attempts", params={"user_id": user_id})
        r.raise_for_status()
        start = r.json()
        attempt_id = start["attempt_id"]
        first_opt = start["quiz"]["questions"][0]["options"][0]
        assert "is_correct" not in first_opt, "ANSWER KEY LEAKED at attempt start!"
        print(f"[4] attempt started id={attempt_id}")

        # 5. Submit (pick the first option of every question)
        outbox_before = len(client.get("/emails/outbox").json())
        answers = [
            {"question_id": q["id"], "selected_option_id": q["options"][0]["id"]}
            for q in start["quiz"]["questions"]
        ]
        r = client.post(
            f"/quizzes/{quiz_id}/attempts/{attempt_id}/submit",
            params={"user_id": user_id},
            json={"answers": answers},
        )
        r.raise_for_status()
        result = r.json()
        print(f"[5] submit -> score={result['score']}/{result['total_questions']} "
              f"({result['percentage']}%)")

        # 6. Re-fetch the result
        r = client.get(f"/users/{user_id}/attempts/{attempt_id}/result")
        r.raise_for_status()
        assert r.json()["score"] == result["score"]
        print("[6] result endpoint OK")

        # 7. Progress
        r = client.get(f"/users/{user_id}/progress")
        r.raise_for_status()
        prog = r.json()
        print(f"[7] progress -> attempts={prog['total_attempts']} "
              f"accuracy={prog['overall_accuracy']}%")

        # 8. Performance
        r = client.get(f"/users/{user_id}/performance")
        r.raise_for_status()
        perf = r.json()
        print(f"[8] performance -> weak_questions={len(perf['weak_questions'])} "
              f"trend_points={len(perf['trend'])}")

        # 9. Completion email was recorded asynchronously in the mock outbox
        deadline = time.time() + 3.0
        outbox = []
        while time.time() < deadline:
            outbox = client.get("/emails/outbox").json()
            if len(outbox) > outbox_before:
                break
            time.sleep(0.1)
        assert len(outbox) > outbox_before, "completion email was not recorded"
        email = outbox[0]
        for field in ["user_name", "to_email", "quiz_title", "score_percent",
                      "performance_message", "completed_at"]:
            assert field in email, f"missing field '{field}' in email outbox"
        assert email["score_percent"] == result["percentage"]
        print(f"[9] email outbox OK — recorded async: '{email['quiz_title']}' "
              f"to {email['to_email']} at {email['score_percent']}%")

        print("\nALL SMOKE TESTS PASSED")


if __name__ == "__main__":
    main()
