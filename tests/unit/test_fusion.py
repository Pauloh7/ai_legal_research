import pytest

from jurisrag.retrieval.fusion import reciprocal_rank_fusion


def test_single_ranking_preserves_order_and_score_formula():
    result = reciprocal_rank_fusion([["a", "b", "c"]], key_fn=lambda x: x, k=60)

    assert [item for item, _ in result] == ["a", "b", "c"]
    assert result[0][1] == pytest.approx(1 / 61)
    assert result[1][1] == pytest.approx(1 / 62)
    assert result[2][1] == pytest.approx(1 / 63)


def test_item_in_both_rankings_outranks_item_in_only_one():
    vector_ranking = ["a", "b", "c"]
    lexical_ranking = ["c", "a", "d"]

    result = reciprocal_rank_fusion([vector_ranking, lexical_ranking], key_fn=lambda x: x)
    ordered = [item for item, _ in result]

    # "a" está bem colocado nos dois rankings -> deve vencer "c" e "b"
    assert ordered[0] == "a"
    assert set(ordered) == {"a", "b", "c", "d"}


def test_deduplicates_by_key_across_rankings():
    result = reciprocal_rank_fusion([["a", "b"], ["a", "b"]], key_fn=lambda x: x)

    assert len(result) == 2
    keys = [item for item, _ in result]
    assert keys.count("a") == 1
    assert keys.count("b") == 1


def test_empty_rankings_returns_empty():
    assert reciprocal_rank_fusion([], key_fn=lambda x: x) == []
    assert reciprocal_rank_fusion([[], []], key_fn=lambda x: x) == []


def test_key_fn_extracts_key_from_complex_items():
    vector_ranking = [{"id": "x", "score": 0.9}, {"id": "y", "score": 0.5}]
    lexical_ranking = [{"id": "y", "score": 1.2}]

    result = reciprocal_rank_fusion(
        [vector_ranking, lexical_ranking], key_fn=lambda row: row["id"]
    )
    ordered_ids = [item["id"] for item, _ in result]

    assert ordered_ids[0] == "y"
    assert set(ordered_ids) == {"x", "y"}
