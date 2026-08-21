import psycopg
from pgvector.psycopg import register_vector

from jurisrag.config import DATABASE_URL, EMBEDDING_DIM


def get_connection() -> psycopg.Connection:
    conn = psycopg.connect(DATABASE_URL, autocommit=True)
    conn.execute("CREATE EXTENSION IF NOT EXISTS vector")
    register_vector(conn)
    return conn


def setup_schema(conn: psycopg.Connection) -> None:
    conn.execute(
        f"""
        CREATE TABLE IF NOT EXISTS ementas (
            id SERIAL PRIMARY KEY,
            source_id TEXT NOT NULL,
            chunk_index INT NOT NULL,
            tribunal TEXT,
            classe TEXT,
            relator TEXT,
            data_julgamento TEXT,
            content TEXT NOT NULL,
            embedding VECTOR({EMBEDDING_DIM}) NOT NULL,
            UNIQUE (source_id, chunk_index)
        )
        """
    )
    conn.execute(
        """
        CREATE INDEX IF NOT EXISTS ementas_embedding_idx
        ON ementas USING hnsw (embedding vector_cosine_ops)
        """
    )


def upsert_chunk(
    conn: psycopg.Connection,
    *,
    source_id: str,
    chunk_index: int,
    tribunal: str | None,
    classe: str | None,
    relator: str | None,
    data_julgamento: str | None,
    content: str,
    embedding: list[float],
) -> None:
    conn.execute(
        """
        INSERT INTO ementas
            (source_id, chunk_index, tribunal, classe, relator, data_julgamento, content, embedding)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
        ON CONFLICT (source_id, chunk_index) DO UPDATE SET
            content = EXCLUDED.content,
            embedding = EXCLUDED.embedding
        """,
        (
            source_id,
            chunk_index,
            tribunal,
            classe,
            relator,
            data_julgamento,
            content,
            embedding,
        ),
    )


def search(conn: psycopg.Connection, embedding: list[float], limit: int = 5) -> list[tuple]:
    return conn.execute(
        """
        SELECT source_id, chunk_index, tribunal, classe, relator, data_julgamento, content,
               1 - (embedding <=> %s) AS score
        FROM ementas
        ORDER BY embedding <=> %s
        LIMIT %s
        """,
        (embedding, embedding, limit),
    ).fetchall()
