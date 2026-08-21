from dataclasses import dataclass

import psycopg

from jurisrag.embeddings.client import embed
from jurisrag.retrieval.fusion import reciprocal_rank_fusion
from jurisrag.store.vector_store import search, search_lexical

# Quantos candidatos buscar de cada método (vetorial e lexical) antes da
# fusão — maior que top_k para dar chance de um item forte num método só
# ainda entrar no resultado final combinado.
CANDIDATE_POOL = 20


@dataclass
class RetrievedChunk:
    source_id: str
    chunk_index: int
    tribunal: str | None
    classe: str | None
    relator: str | None
    data_julgamento: str | None
    content: str
    score: float


def retrieve(
    conn: psycopg.Connection, question: str, top_k: int = 5
) -> list[RetrievedChunk]:
    """Busca híbrida: funde busca vetorial (semântica) e lexical (ts_rank_cd)
    via Reciprocal Rank Fusion, para cobrir tanto perguntas conceituais
    quanto termos jurídicos exatos (número de lei, súmula) que a similaridade
    semântica sozinha tende a não priorizar."""
    query_embedding = embed(question)

    vector_rows = search(conn, query_embedding, limit=CANDIDATE_POOL)
    lexical_rows = search_lexical(conn, question, limit=CANDIDATE_POOL)

    fused = reciprocal_rank_fusion(
        [vector_rows, lexical_rows],
        key_fn=lambda row: (row[0], row[1]),  # (source_id, chunk_index)
    )

    return [
        RetrievedChunk(
            source_id=row[0],
            chunk_index=row[1],
            tribunal=row[2],
            classe=row[3],
            relator=row[4],
            data_julgamento=row[5],
            content=row[6],
            score=fused_score,
        )
        for row, fused_score in fused[:top_k]
    ]
