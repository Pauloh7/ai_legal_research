import pytest

from jurisrag.evaluation.metrics import (
    hit_at_k,
    mean_reciprocal_rank,
    recall_at_k,
    reciprocal_rank,
)


def test_reciprocal_rank_first_position():
    assert reciprocal_rank(["A", "B", "C"], "A") == 1.0


def test_reciprocal_rank_third_position():
    assert reciprocal_rank(["A", "B", "C"], "C") == pytest.approx(1 / 3)


def test_reciprocal_rank_not_found():
    assert reciprocal_rank(["A", "B"], "Z") == 0.0


def test_hit_at_k_true_within_window():
    assert hit_at_k(["A", "B", "C"], "B", k=3) is True


def test_hit_at_k_false_outside_window():
    assert hit_at_k(["A", "B", "C"], "C", k=2) is False


def test_mean_reciprocal_rank():
    assert mean_reciprocal_rank([1.0, 0.5, 0.0]) == pytest.approx(0.5)


def test_mean_reciprocal_rank_empty():
    assert mean_reciprocal_rank([]) == 0.0


def test_recall_at_k():
    assert recall_at_k([True, True, False, False]) == pytest.approx(0.5)


def test_recall_at_k_empty():
    assert recall_at_k([]) == 0.0
