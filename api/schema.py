from pydantic import BaseModel


class AskInput(BaseModel):
    """Schema de entrada da pergunta feita ao sistema de RAG.

    Attributes:
        question (str): Pergunta em linguagem natural.
        top_k (int): Quantidade de chunks recuperados usados como contexto.
    """

    question: str
    top_k: int = 5


class SourceOutput(BaseModel):
    source_id: str
    chunk_index: int
    tribunal: str | None = None
    classe: str | None = None
    score: float


class AskResponse(BaseModel):
    """Schema de resposta do endpoint /ask.

    Attributes:
        answer (str): Resposta gerada pelo modelo com base nas fontes recuperadas.
        sources (list[SourceOutput]): Trechos usados como contexto, com score de similaridade.
    """

    answer: str
    sources: list[SourceOutput]
