"""Avaliação manual de qualidade do retrieval.

Requer Postgres (com pgvector) e Ollama rodando, além da base já indexada via
`python scripts/ingest.py`. Não roda no CI porque depende de serviços externos
e de um modelo de embeddings real — mede recall@k contra um conjunto de
perguntas com fonte esperada conhecida (golden set).

Uso:
    poetry run python tests/manual/eval_retrieval.py
"""

from jurisrag.retrieval.retriever import retrieve
from jurisrag.store.vector_store import get_connection

GOLDEN_SET = [
    {
        "question": "Cabe indenização por dano moral por inscrição indevida em cadastro de inadimplentes?",
        "expected_source_id": "SAMPLE-0001",
    },
    {
        "question": "Multa por rescisão antecipada de contrato de prestação de serviços pode ser considerada abusiva?",
        "expected_source_id": "SAMPLE-0002",
    },
    {
        "question": "É possível conceder tutela de urgência para fornecimento de medicamento?",
        "expected_source_id": "SAMPLE-0003",
    },
    {
        "question": "Como funciona a revisão do valor da pensão alimentícia?",
        "expected_source_id": "SAMPLE-0004",
    },
    {
        "question": "Quais os requisitos para reconhecimento de usucapião extraordinária?",
        "expected_source_id": "SAMPLE-0005",
    },
    {
        "question": "Quais requisitos para ação renovatória de contrato de locação comercial?",
        "expected_source_id": "SAMPLE-0006",
    },
]


def recall_at_k(top_k: int = 3) -> float:
    conn = get_connection()
    hits = 0

    for case in GOLDEN_SET:
        retrieved = retrieve(conn, case["question"], top_k=top_k)
        retrieved_ids = {chunk.source_id for chunk in retrieved}

        hit = case["expected_source_id"] in retrieved_ids
        hits += hit

        print(
            f"{'OK ' if hit else 'MISS'} | {case['question'][:60]!r} "
            f"-> esperado {case['expected_source_id']}, recuperado {sorted(retrieved_ids)}"
        )

    score = hits / len(GOLDEN_SET)
    print(f"\nrecall@{top_k}: {score:.2%} ({hits}/{len(GOLDEN_SET)})")
    return score


if __name__ == "__main__":
    recall_at_k()
