"""Unit tests for the performance message calculation."""

from app.services.email_service import performance_message


def test_excellent():
    assert performance_message(100.0).startswith("Excellent")
    assert performance_message(90.0).startswith("Excellent")


def test_great_job():
    assert performance_message(89.99).startswith("Great")
    assert performance_message(75.0).startswith("Great")


def test_good_effort():
    assert performance_message(74.99).startswith("Good")
    assert performance_message(50.0).startswith("Good")


def test_keep_practicing():
    assert performance_message(49.99).startswith("Keep")
    assert performance_message(0.0).startswith("Keep")
