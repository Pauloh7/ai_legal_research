import json

import ollama

from jurisrag.config import CHAT_MODEL, OLLAMA_HOST
from jurisrag.retrieval.retriever import RetrievedChunk

_client = ollama.Client(host=OLLAMA_HOST)

PROMPT_TEMPLATE = """Pergunta: {question}

Trechos de ementas candidatos, numerados:

{candidates}

Ordene os números dos trechos do mais relevante ao menos relevante para \
responder a pergunta. Responda só com JSON no formato \
{{"ranking": [numeros]}}, sem texto adicional."""


def rerank(question: str, chunks: list[RetrievedChunk], top_k: int) -> list[RetrievedChunk]:
    """Reordena os chunks recuperados usando o próprio LLM como reranker.

    Ollama não expõe um endpoint de cross-encoder dedicado. Em vez de somar
    uma dependência pesada (sentence-transformers + torch) só para isso,
    reaproveita o qwen3:8b já usado na geração: ele lê pergunta e candidatos
    juntos — o que um cross-encoder faz por design, ao contrário da busca
    vetorial/lexical, que pontuam cada chunk isoladamente — e devolve a
    ordem de relevância.
    """
    if len(chunks) <= 1:
        return chunks[:top_k]

    candidates = "\n\n".join(
        f"[{i + 1}] {chunk.content[:600]}" for i, chunk in enumerate(chunks)
    )

    response = _client.chat(
        model=CHAT_MODEL,
        messages=[
            {
                "role": "user",
                "content": PROMPT_TEMPLATE.format(
                    question=question, candidates=candidates
                ),
            }
        ],
        format="json",
    )

    order = _parse_ranking(response["message"]["content"], len(chunks))
    return [chunks[i] for i in order][:top_k]


def _parse_ranking(raw: str, n: int) -> list[int]:
    """Converte a resposta do LLM numa lista de índices 0-based válida.

    Cai de volta pra ordem original (a da fusão RRF) se o LLM devolver algo
    malformado, fora do intervalo ou repetido — reranking é uma melhoria,
    não pode derrubar o pipeline nem duplicar chunks no resultado.
    """
    try:
        ranking = json.loads(raw)["ranking"]
        candidates = [i - 1 for i in ranking if isinstance(i, int) and 1 <= i <= n]
    except (json.JSONDecodeError, KeyError, TypeError):
        candidates = []

    order: list[int] = []
    seen: set[int] = set()
    for i in candidates:
        if i not in seen:
            order.append(i)
            seen.add(i)

    order += [i for i in range(n) if i not in seen]
    return order
