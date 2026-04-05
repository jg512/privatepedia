from __future__ import annotations

import json
import math
from collections import Counter
from pathlib import Path

from .models import Note
from .obsidian import read_notes

VECTOR_SIZE = 256


def hashed_semantic_vector(tokens: list[str]) -> list[float]:
    vector = [0.0] * VECTOR_SIZE
    if not tokens:
        return vector
    for token in tokens:
        token = token.lower()
        features = {token}
        if len(token) > 4:
            features.update(token[i : i + 3] for i in range(len(token) - 2))
        for feature in features:
            slot = hash(feature) % VECTOR_SIZE
            vector[slot] += 1.0
    norm = math.sqrt(sum(value * value for value in vector))
    if norm == 0:
        return vector
    return [value / norm for value in vector]


def build_index(vault_path: Path, index_path: Path) -> dict:
    notes = read_notes(vault_path)
    doc_freq = Counter()
    note_dicts = []
    for note in notes:
        unique_tokens = set(note.tokens)
        doc_freq.update(unique_tokens)
        note.semantic_vector = hashed_semantic_vector(note.tokens)
        note_dicts.append(note.to_dict())
    index = {
        "vault_path": str(vault_path),
        "note_count": len(notes),
        "doc_freq": dict(doc_freq),
        "notes": note_dicts,
    }
    index_path.parent.mkdir(parents=True, exist_ok=True)
    index_path.write_text(json.dumps(index, indent=2), encoding="utf-8")
    return index


def load_index(index_path: Path) -> dict:
    raw = json.loads(index_path.read_text(encoding="utf-8"))
    raw["notes"] = [Note.from_dict(note) for note in raw["notes"]]
    return raw
