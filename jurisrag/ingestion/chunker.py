from dataclasses import dataclass


@dataclass
class Chunk:
    text: str
    index: int


def chunk_text(text: str, max_chars: int = 800, overlap: int = 120) -> list[Chunk]:
    """Divide um texto em pedaços de tamanho limitado, com sobreposição.

    Evita cortar no meio de uma palavra: quando o limite cai dentro de uma
    palavra, estende até o próximo espaço em branco (respeitando uma
    distância máxima), para não fragmentar termos jurídicos relevantes.
    """
    text = text.strip()
    if not text:
        return []

    if overlap >= max_chars:
        raise ValueError("overlap deve ser menor que max_chars")

    chunks: list[Chunk] = []
    start = 0
    index = 0
    length = len(text)

    while start < length:
        end = min(start + max_chars, length)

        if end < length:
            next_space = text.find(" ", end)
            if next_space != -1 and next_space - end < 80:
                end = next_space

        piece = text[start:end].strip()
        if piece:
            chunks.append(Chunk(text=piece, index=index))
            index += 1

        if end >= length:
            break

        start = end - overlap

    return chunks
