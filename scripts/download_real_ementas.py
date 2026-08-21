"""Baixa um lote de ementas reais do TJAL (Tribunal de Justiça de Alagoas) a
partir do dataset público `joelniklaus/brazilian_court_decisions` no Hugging
Face, e converte para o mesmo formato JSON que `scripts/ingest.py` espera
(o mesmo usado em `data/sample_ementas.json`).

Fonte: https://huggingface.co/datasets/joelniklaus/brazilian_court_decisions
4.043 decisões reais do TJAL, sem licença formal declarada pelo mantenedor do
dataset — o próprio card do dataset orienta o uso conforme a legislação
brasileira (decisões judiciais são atos processuais públicos). Usado aqui
apenas para fins de estudo/portfólio.

O dataset não tem um campo de "classe processual" (ex: Apelação Cível); o
campo `orgao_julgador` (câmara julgadora, ex: "1ª Câmara Cível") é reaproveitado
no campo `classe` do nosso schema por ser o metadado mais próximo disponível.

Uso:
    poetry run python scripts/download_real_ementas.py
    poetry run python scripts/download_real_ementas.py --split test --limit 40
"""

import argparse
import json
import urllib.request
from datetime import datetime
from pathlib import Path

DATASET_URL = (
    "https://huggingface.co/datasets/joelniklaus/brazilian_court_decisions"
    "/resolve/main/{split}.jsonl"
)
TRIBUNAL = "TJAL"


def _parse_date(value: str) -> str | None:
    """Converte DD/MM/YYYY (formato do dataset) para YYYY-MM-DD."""
    try:
        return datetime.strptime(value, "%d/%m/%Y").strftime("%Y-%m-%d")
    except (ValueError, TypeError):
        return None


def download_records(split: str) -> list[dict]:
    url = DATASET_URL.format(split=split)
    with urllib.request.urlopen(url) as response:
        raw = response.read().decode("utf-8")

    return [json.loads(line) for line in raw.splitlines() if line.strip()]


def to_document(record: dict) -> dict | None:
    ementa = (record.get("ementa_text") or "").strip()
    source_id = record.get("process_number")

    if not ementa or not source_id:
        return None

    return {
        "source_id": source_id,
        "tribunal": TRIBUNAL,
        "classe": record.get("orgao_julgador"),
        "relator": record.get("judge_relator"),
        "data_julgamento": _parse_date(record.get("publish_date")),
        "ementa": ementa,
    }


def main(split: str, limit: int, out_path: Path) -> None:
    records = download_records(split)

    documents = []
    for record in records:
        document = to_document(record)
        if document is not None:
            documents.append(document)
        if len(documents) >= limit:
            break

    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(
        json.dumps(documents, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    print(f"{len(documents)} ementas reais (TJAL) salvas em {out_path}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Baixa ementas reais do TJAL (dataset público no Hugging Face)."
    )
    parser.add_argument(
        "--split",
        default="test",
        choices=["train", "validation", "test"],
        help="Split do dataset a usar (default: test, o menor, com 405 registros).",
    )
    parser.add_argument(
        "--limit",
        type=int,
        default=40,
        help="Número máximo de ementas a baixar (default: 40).",
    )
    parser.add_argument(
        "--out",
        type=Path,
        default=Path("data/tjal_ementas.json"),
        help="Caminho de saída (default: data/tjal_ementas.json).",
    )
    args = parser.parse_args()
    main(args.split, args.limit, args.out)
