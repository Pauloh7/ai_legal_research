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
    conn.execute(
        """
        ALTER TABLE ementas
        ADD COLUMN IF NOT EXISTS content_tsv tsvector
        GENERATED ALWAYS AS (to_tsvector('portuguese', content)) STORED
        """
    )
    conn.execute(
        """
        CREATE INDEX IF NOT EXISTS ementas_content_tsv_idx
        ON ementas USING GIN (content_tsv)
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
    """Busca vetorial: ordena por similaridade de cosseno ao embedding da pergunta.

    Desempata por `id` para dar ordem estável entre execuções — sem isso,
    empates de distância não têm ordem garantida pelo Postgres.
    """
    return conn.execute(
        """
        SELECT source_id, chunk_index, tribunal, classe, relator, data_julgamento, content,
               1 - (embedding <=> %s::vector) AS score
        FROM ementas
        ORDER BY embedding <=> %s::vector, id
        LIMIT %s
        """,
        (embedding, embedding, limit),
    ).fetchall()


def search_lexical(conn: psycopg.Connection, query: str, limit: int = 5) -> list[tuple]:
    """Busca lexical: ordena por ts_rank_cd do Postgres sobre o texto do chunk.

    Complementa a busca vetorial para termos jurídicos exatos (número de lei,
    súmula, nome de parte) que a similaridade semântica pode não priorizar.

    Usa OR entre os termos da pergunta (via `to_tsquery` sobre os lexemas
    extraídos com `to_tsvector`), não AND (o comportamento padrão de
    `plainto_tsquery`): perguntas em linguagem natural raramente têm *todos*
    os seus termos presentes num único chunk, então exigir todos undermina o
    propósito da busca lexical. Com OR, `ts_rank_cd` ainda pontua mais alto
    quem casa mais termos — só não descarta quem casa só um.

    Desempata por `id` (mesma razão do desempate em `search`): sem isso,
    empates de `ts_rank_cd` — comuns aqui, já que o score é discreto — davam
    resultados diferentes entre execuções idênticas, mudando quem entra no
    pool de candidatos passado para a fusão RRF.
    """
    return conn.execute(
        """
        WITH query AS (
            SELECT to_tsquery(
                'portuguese',
                array_to_string(tsvector_to_array(to_tsvector('portuguese', %s)), ' | ')
            ) AS tsq
        )
        SELECT source_id, chunk_index, tribunal, classe, relator, data_julgamento, content,
               ts_rank_cd(content_tsv, query.tsq) AS score
        FROM ementas, query
        WHERE content_tsv @@ query.tsq
        ORDER BY score DESC, id
        LIMIT %s
        """,
        (query, limit),
    ).fetchall()
