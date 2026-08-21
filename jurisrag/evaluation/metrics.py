def reciprocal_rank(retrieved_ids: list[str], expected_id: str) -> float:
    """1/posição do primeiro acerto (1-indexado), ou 0.0 se não encontrado."""
    for rank, source_id in enumerate(retrieved_ids, start=1):
        if source_id == expected_id:
            return 1 / rank
    return 0.0


def hit_at_k(retrieved_ids: list[str], expected_id: str, k: int) -> bool:
    return expected_id in retrieved_ids[:k]


def mean_reciprocal_rank(reciprocal_ranks: list[float]) -> float:
    if not reciprocal_ranks:
        return 0.0
    return sum(reciprocal_ranks) / len(reciprocal_ranks)


def recall_at_k(hits: list[bool]) -> float:
    if not hits:
        return 0.0
    return sum(hits) / len(hits)
