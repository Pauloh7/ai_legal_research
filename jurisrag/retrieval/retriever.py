from dataclasses import dataclass

import psycopg

from jurisrag.embeddings.client import embed
from jurisrag.store.vector_store import search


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
    query_embedding = embed(question)
    rows = search(conn, query_embedding, limit=top_k)

    return [
        RetrievedChunk(
            source_id=row[0],
            chunk_index=row[1],
            tribunal=row[2],
            classe=row[3],
            relator=row[4],
            data_julgamento=row[5],
            content=row[6],
            score=row[7],
        )
        for row in rows
    ]
