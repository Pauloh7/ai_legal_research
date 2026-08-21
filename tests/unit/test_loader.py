import json

from jurisrag.ingestion.loader import load_documents


def test_load_documents_parses_all_fields(tmp_path):
    payload = [
        {
            "source_id": "TEST-0001",
            "ementa": "Conteúdo da ementa de teste.",
            "tribunal": "Tribunal Fictício",
            "classe": "Apelação Cível",
            "relator": "Des. Teste",
            "data_julgamento": "2025-01-01",
        }
    ]
    path = tmp_path / "docs.json"
    path.write_text(json.dumps(payload), encoding="utf-8")

    documents = load_documents(path)

    assert len(documents) == 1
    assert documents[0].source_id == "TEST-0001"
    assert documents[0].ementa == "Conteúdo da ementa de teste."
    assert documents[0].relator == "Des. Teste"


def test_load_documents_allows_missing_optional_fields(tmp_path):
    payload = [{"source_id": "TEST-0002", "ementa": "Texto mínimo."}]
    path = tmp_path / "docs.json"
    path.write_text(json.dumps(payload), encoding="utf-8")

    documents = load_documents(path)

    assert documents[0].tribunal is None
    assert documents[0].classe is None
    assert documents[0].relator is None
    assert documents[0].data_julgamento is None
