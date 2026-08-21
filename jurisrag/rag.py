from dataclasses import dataclass

import psycopg

from jurisrag.generation.answer import generate_answer
from jurisrag.retrieval.retriever import RetrievedChunk, retrieve


@dataclass
class RAGResult:
    answer: str
    sources: list[RetrievedChunk]


def ask(conn: psycopg.Connection, question: str, top_k: int = 5) -> RAGResult:
    chunks = retrieve(conn, question, top_k=top_k)
    answer = generate_answer(question, chunks)
    return RAGResult(answer=answer, sources=chunks)
