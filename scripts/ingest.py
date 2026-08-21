import argparse
from pathlib import Path

from jurisrag.embeddings.client import embed
from jurisrag.ingestion.chunker import chunk_text
from jurisrag.ingestion.loader import load_documents
from jurisrag.store.vector_store import get_connection, setup_schema, upsert_chunk


def main(path: Path) -> None:
    conn = get_connection()
    setup_schema(conn)

    documents = load_documents(path)
    total_chunks = 0

    for document in documents:
        for chunk in chunk_text(document.ementa):
            upsert_chunk(
                conn,
                source_id=document.source_id,
                chunk_index=chunk.index,
                tribunal=document.tribunal,
                classe=document.classe,
                relator=document.relator,
                data_julgamento=document.data_julgamento,
                content=chunk.text,
                embedding=embed(chunk.text),
            )
            total_chunks += 1

    print(f"{len(documents)} documentos processados, {total_chunks} chunks indexados.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Indexa ementas no pgvector.")
    parser.add_argument(
        "path",
        type=Path,
        nargs="?",
        default=Path("data/sample_ementas.json"),
        help="Caminho para o JSON de ementas (default: data/sample_ementas.json)",
    )
    args = parser.parse_args()
    main(args.path)
