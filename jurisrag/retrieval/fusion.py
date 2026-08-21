from typing import Callable, TypeVar

T = TypeVar("T")
K = TypeVar("K")


def reciprocal_rank_fusion(
    rankings: list[list[T]],
    key_fn: Callable[[T], K],
    k: int = 60,
) -> list[tuple[T, float]]:
    """Combina múltiplos rankings (cada um já ordenado por relevância) num
    único ranking via Reciprocal Rank Fusion.

    Cada item recebe 1/(k + posição) em cada ranking em que aparece; os
    itens são reordenados pela soma desses escores. Isso evita ter que
    normalizar escores de escalas diferentes (ex: similaridade de cosseno
    entre 0 e 1 vs. ts_rank do Postgres) para combinar busca vetorial e
    lexical — só a posição relativa em cada ranking importa.

    `k` é a constante usual de RRF (padrão 60, do paper original de Cormack
    et al.): valores maiores achatam a diferença entre posições próximas do
    topo, dando mais peso a um item aparecer em múltiplos rankings do que a
    estar no primeiro lugar de um só.
    """
    scores: dict[K, float] = {}
    items: dict[K, T] = {}

    for ranking in rankings:
        for rank, item in enumerate(ranking, start=1):
            key = key_fn(item)
            scores[key] = scores.get(key, 0.0) + 1 / (k + rank)
            items.setdefault(key, item)

    ordered_keys = sorted(scores, key=lambda key: scores[key], reverse=True)
    return [(items[key], scores[key]) for key in ordered_keys]
