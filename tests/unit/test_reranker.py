from jurisrag.retrieval.reranker import _parse_ranking, rerank
from jurisrag.retrieval.retriever import RetrievedChunk


def _chunk(source_id):
    return RetrievedChunk(
        source_id=source_id,
        chunk_index=0,
        tribunal=None,
        classe=None,
        relator=None,
        data_julgamento=None,
        content=f"conteúdo de {source_id}",
        score=0.5,
    )


def test_parse_ranking_valid_full_order():
    assert _parse_ranking('{"ranking": [3, 1, 2]}', 3) == [2, 0, 1]


def test_parse_ranking_missing_indices_appended_in_original_order():
    assert _parse_ranking('{"ranking": [2]}', 3) == [1, 0, 2]


def test_parse_ranking_out_of_range_ignored():
    assert _parse_ranking('{"ranking": [5, 1]}', 3) == [0, 1, 2]


def test_parse_ranking_duplicates_deduped():
    assert _parse_ranking('{"ranking": [1, 1, 2]}', 3) == [0, 1, 2]


def test_parse_ranking_malformed_json_falls_back_to_original_order():
    assert _parse_ranking("not json", 3) == [0, 1, 2]


def test_parse_ranking_missing_key_falls_back_to_original_order():
    assert _parse_ranking('{"other": []}', 3) == [0, 1, 2]


def test_rerank_short_circuits_for_zero_or_one_chunk():
    assert rerank("pergunta", [], top_k=5) == []

    chunk = _chunk("SAMPLE-0001")
    assert rerank("pergunta", [chunk], top_k=5) == [chunk]
