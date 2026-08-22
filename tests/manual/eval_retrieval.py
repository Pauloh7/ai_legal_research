"""Avaliação manual de qualidade do retrieval.

Requer Postgres (com pgvector) e Ollama rodando, além da base já indexada via
`python scripts/ingest.py`. Não roda no CI porque depende de serviços externos
e de um modelo de embeddings real — mede recall@k e MRR contra um conjunto de
perguntas com fonte esperada conhecida (golden set), e grava o resultado em
evals/results/ para permitir comparar a qualidade do retrieval ao longo do
tempo (por commit).

Mede duas etapas separadamente sobre o mesmo pool de candidatos: a fusão
híbrida (RRF) crua, e o resultado depois do reranking via LLM
(`jurisrag/retrieval/reranker.py`) — o mesmo passo que `rag.ask()` usa antes
de gerar a resposta. Isso serve pra responder objetivamente "o reranking
ajuda?", em vez de só supor pelo comportamento em algumas perguntas manuais.

Uso:
    poetry run python tests/manual/eval_retrieval.py
"""

import json
import subprocess
from datetime import datetime, timezone
from pathlib import Path

from jurisrag.evaluation.golden_set import GOLDEN_SET
from jurisrag.evaluation.metrics import hit_at_k, mean_reciprocal_rank, reciprocal_rank
from jurisrag.retrieval.reranker import rerank
from jurisrag.retrieval.retriever import retrieve
from jurisrag.store.vector_store import get_connection

RESULTS_DIR = Path(__file__).resolve().parents[2] / "evals" / "results"
K_VALUES = (1, 3, 5, 10)
MAX_K = max(K_VALUES)
STAGES = ("hybrid", "hybrid_reranked")


def _git_sha() -> str:
    try:
        return subprocess.check_output(
            ["git", "rev-parse", "--short", "HEAD"], text=True, stderr=subprocess.DEVNULL
        ).strip()
    except Exception:
        return "unknown"


def _score(retrieved_ids: list[str], expected_id: str) -> dict:
    return {
        "retrieved_ids": retrieved_ids,
        "reciprocal_rank": reciprocal_rank(retrieved_ids, expected_id),
        "hits": {k: hit_at_k(retrieved_ids, expected_id, k) for k in K_VALUES},
    }


def run() -> dict:
    conn = get_connection()
    per_question = []

    for case in GOLDEN_SET:
        question = case["question"]
        expected_id = case["expected_source_id"]

        candidates = retrieve(conn, question, top_k=MAX_K)
        reranked = rerank(question, candidates, top_k=MAX_K)

        per_question.append(
            {
                "question": question,
                "expected_source_id": expected_id,
                "hybrid": _score([c.source_id for c in candidates], expected_id),
                "hybrid_reranked": _score(
                    [c.source_id for c in reranked], expected_id
                ),
            }
        )

    stages = {}
    for stage in STAGES:
        recall = {
            k: sum(q[stage]["hits"][k] for q in per_question) / len(per_question)
            for k in K_VALUES
        }
        mrr = mean_reciprocal_rank([q[stage]["reciprocal_rank"] for q in per_question])
        stages[stage] = {
            "recall_at_k": {f"recall@{k}": score for k, score in recall.items()},
            "mrr": mrr,
        }

    return {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "git_sha": _git_sha(),
        "golden_set_size": len(per_question),
        **stages,
        "per_question": per_question,
    }


def _print_report(result: dict) -> None:
    for q in result["per_question"]:
        hybrid_hit = q["hybrid"]["hits"][3]
        reranked_hit = q["hybrid_reranked"]["hits"][3]
        flag = "  " if hybrid_hit == reranked_hit else "<>"
        print(
            f"{'OK ' if reranked_hit else 'MISS'} {flag} | {q['question'][:55]!r} "
            f"-> esperado {q['expected_source_id']}, "
            f"híbrido(top3) {q['hybrid']['retrieved_ids'][:3]}, "
            f"reranked(top3) {q['hybrid_reranked']['retrieved_ids'][:3]}"
        )

    print()
    for stage in STAGES:
        print(f"-- {stage} --")
        for label, score in result[stage]["recall_at_k"].items():
            print(f"{label}: {score:.2%}")
        print(f"MRR: {result[stage]['mrr']:.4f}")
        print()


def _save_result(result: dict) -> Path:
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    safe_timestamp = result["timestamp"].replace(":", "-")
    out_path = RESULTS_DIR / f"{safe_timestamp}_{result['git_sha']}.json"
    out_path.write_text(json.dumps(result, indent=2, ensure_ascii=False), encoding="utf-8")
    return out_path


def main() -> None:
    result = run()
    _print_report(result)

    out_path = _save_result(result)
    print(f"Resultado salvo em {out_path}")


if __name__ == "__main__":
    main()
