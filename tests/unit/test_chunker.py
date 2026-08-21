import pytest

from jurisrag.ingestion.chunker import chunk_text


def test_empty_text_returns_no_chunks():
    assert chunk_text("") == []
    assert chunk_text("   ") == []


def test_short_text_returns_single_chunk():
    chunks = chunk_text("Texto curto de ementa.", max_chars=800, overlap=120)

    assert len(chunks) == 1
    assert chunks[0].text == "Texto curto de ementa."
    assert chunks[0].index == 0


def test_long_text_is_split_into_multiple_chunks():
    text = "palavra " * 500  # bem maior que max_chars

    chunks = chunk_text(text, max_chars=200, overlap=40)

    assert len(chunks) > 1
    assert all(chunk.text for chunk in chunks)
    # índices sequenciais a partir de 0
    assert [chunk.index for chunk in chunks] == list(range(len(chunks)))


def test_chunks_have_overlap():
    text = "abcdefghij " * 50

    chunks = chunk_text(text, max_chars=100, overlap=30)

    first_tail = chunks[0].text[-10:]
    second_text = chunks[1].text

    assert first_tail[:5] in second_text or first_tail in second_text


def test_extends_forward_to_avoid_cutting_word_when_space_is_near():
    # max_chars=100 cai no meio da sequência de "b" (índices 91-110); como há um
    # espaço próximo em 111, o chunk deve se estender até lá em vez de cortar a palavra.
    text = "a" * 90 + " " + "b" * 20 + " " + "c" * 20

    chunks = chunk_text(text, max_chars=100, overlap=10)

    assert chunks[0].text == "a" * 90 + " " + "b" * 20


def test_cuts_mid_word_when_no_space_within_extension_window():
    # Quando não há espaço nos próximos 80 caracteres após o limite, o chunk
    # é cortado no limite mesmo assim, em vez de crescer indefinidamente.
    text = "a" * 100 + "b" * 200

    chunks = chunk_text(text, max_chars=100, overlap=10)

    assert chunks[0].text == "a" * 100


def test_overlap_must_be_smaller_than_max_chars():
    with pytest.raises(ValueError):
        chunk_text("qualquer texto", max_chars=100, overlap=100)
