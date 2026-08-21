import ollama

from jurisrag.config import EMBEDDING_MODEL, OLLAMA_HOST

_client = ollama.Client(host=OLLAMA_HOST)


def embed(text: str) -> list[float]:
    response = _client.embeddings(model=EMBEDDING_MODEL, prompt=text)
    return response["embedding"]
