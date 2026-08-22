from dataclasses import dataclass

import psycopg

from jurisrag.generation.answer import generate_answer
from jurisrag.retrieval.reranker import rerank
from jurisrag.retrieval.retriever import RetrievedChunk, retrieve

# Quantos candidatos pedir da busca híbrida antes do reranking — maior que
# top_k para dar ao reranker (que enxerga pergunta e candidatos juntos, algo
# que a fusão RRF não faz) chance de promover um chunk que RRF deixou fora
# do topo.
RERANK_POOL = 10


@dataclass
class RAGResult:
    answer: str
    sources: list[RetrievedChunk]


def ask(conn: psycopg.Connection, question: str, top_k: int = 5) -> RAGResult:
    candidates = retrieve(conn, question, top_k=RERANK_POOL)
    chunks = rerank(question, candidates, top_k=top_k)
    answer = generate_answer(question, chunks)
    return RAGResult(answer=answer, sources=chunks)
