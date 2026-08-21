import json
from dataclasses import dataclass
from pathlib import Path


@dataclass
class Document:
    source_id: str
    ementa: str
    tribunal: str | None = None
    classe: str | None = None
    relator: str | None = None
    data_julgamento: str | None = None


def load_documents(path: Path) -> list[Document]:
    raw = json.loads(Path(path).read_text(encoding="utf-8"))

    return [
        Document(
            source_id=item["source_id"],
            ementa=item["ementa"],
            tribunal=item.get("tribunal"),
            classe=item.get("classe"),
            relator=item.get("relator"),
            data_julgamento=item.get("data_julgamento"),
        )
        for item in raw
    ]
