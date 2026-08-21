import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI

from api.schema import AskInput, AskResponse
from jurisrag import rag
from jurisrag.store.vector_store import get_connection, setup_schema

logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Abre a conexão com o Postgres/pgvector e garante o schema no startup."""
    conn = get_connection()
    setup_schema(conn)
    app.state.conn = conn

    try:
        yield
    finally:
        conn.close()


app = FastAPI(lifespan=lifespan)


@app.get("/status")
def status() -> dict:
    return {"status": "ok"}


@app.post("/ask", response_model=AskResponse)
def ask(payload: AskInput) -> dict:
    """Recupera ementas relevantes por similaridade vetorial e gera uma resposta citada."""
    result = rag.ask(app.state.conn, payload.question, top_k=payload.top_k)

    return {
        "answer": result.answer,
        "sources": [
            {
                "source_id": chunk.source_id,
                "chunk_index": chunk.chunk_index,
                "tribunal": chunk.tribunal,
                "classe": chunk.classe,
                "score": round(chunk.score, 4),
            }
            for chunk in result.sources
        ],
    }
