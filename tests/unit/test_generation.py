from jurisrag.generation.answer import build_context, generate_answer
from jurisrag.retrieval.retriever import RetrievedChunk


def _chunk(source_id="SAMPLE-0001", content="Conteúdo da ementa."):
    return RetrievedChunk(
        source_id=source_id,
        chunk_index=0,
        tribunal="Tribunal Fictício",
        classe="Apelação Cível",
        relator="Des. Teste",
        data_julgamento="2025-01-01",
        content=content,
        score=0.87,
    )


def test_build_context_includes_source_id_and_content():
    context = build_context([_chunk()])

    assert "[SAMPLE-0001]" in context
    assert "Conteúdo da ementa." in context
    assert "Tribunal Fictício" in context


def test_build_context_joins_multiple_chunks():
    context = build_context([_chunk("SAMPLE-0001"), _chunk("SAMPLE-0002")])

    assert "[SAMPLE-0001]" in context
    assert "[SAMPLE-0002]" in context


def test_generate_answer_short_circuits_when_no_chunks():
    answer = generate_answer("Pergunta qualquer?", [])

    assert "não encontrei" in answer.lower()
