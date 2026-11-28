"""Unit tests for the percentage helper."""

from app.utils import percentage


def test_basic():
    assert percentage(3, 5) == 60.0
    assert percentage(0, 5) == 0.0
    assert percentage(5, 5) == 100.0


def test_rounding():
    assert percentage(1, 3) == 33.33
    assert percentage(2, 3) == 66.67


def test_zero_total():
    assert percentage(0, 0) == 0.0
    assert percentage(5, 0) == 0.0
