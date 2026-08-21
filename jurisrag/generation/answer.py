import ollama

from jurisrag.config import CHAT_MODEL, OLLAMA_HOST
from jurisrag.retrieval.retriever import RetrievedChunk

_client = ollama.Client(host=OLLAMA_HOST)

SYSTEM_PROMPT = """Você é um assistente jurídico que responde exclusivamente com base \
nas ementas fornecidas no contexto.

Regras:
- Cite sempre o identificador entre colchetes (ex: [SAMPLE-0001]) da(s) ementa(s) \
usada(s) para compor a resposta.
- Se o contexto fornecido não tiver informação suficiente para responder, diga isso \
explicitamente em vez de inventar uma resposta.
- Não afirme nada que não esteja apoiado no conteúdo fornecido."""


def build_context(chunks: list[RetrievedChunk]) -> str:
    parts = []
    for chunk in chunks:
        header = (
            f"[{chunk.source_id}] "
            f"({chunk.tribunal or '—'}, {chunk.classe or '—'}, "
            f"relator: {chunk.relator or '—'}, {chunk.data_julgamento or '—'})"
        )
        parts.append(f"{header}\n{chunk.content}")

    return "\n\n".join(parts)


def generate_answer(question: str, chunks: list[RetrievedChunk]) -> str:
    if not chunks:
        return "Não encontrei ementas relacionadas a essa pergunta na base indexada."

    context = build_context(chunks)

    response = _client.chat(
        model=CHAT_MODEL,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {
                "role": "user",
                "content": f"Ementas recuperadas:\n\n{context}\n\nPergunta: {question}",
            },
        ],
    )

    return response["message"]["content"]
