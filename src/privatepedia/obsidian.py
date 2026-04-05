from __future__ import annotations

import re
from collections import defaultdict
from pathlib import Path

from .models import Note

WIKILINK_RE = re.compile(r"\[\[([^\]|#]+)(?:#[^\]|]+)?(?:\|[^\]]+)?\]\]")
TAG_RE = re.compile(r"(?<!\w)#([A-Za-z0-9_\-/]+)")
TOKEN_RE = re.compile(r"[A-Za-z0-9][A-Za-z0-9_\-/]{1,}")
FRONTMATTER_RE = re.compile(r"^---\n.*?\n---\n", re.DOTALL)


def normalize_note_name(value: str) -> str:
    return value.strip().replace("\\", "/").split("/")[-1].lower()


def tokenize(text: str) -> list[str]:
    return [token.lower() for token in TOKEN_RE.findall(text)]


def read_notes(vault_path: Path) -> list[Note]:
    notes: list[Note] = []
    for path in sorted(vault_path.rglob("*.md")):
        raw = path.read_text(encoding="utf-8", errors="ignore")
        content = FRONTMATTER_RE.sub("", raw, count=1)
        links = [normalize_note_name(match.group(1)) for match in WIKILINK_RE.finditer(content)]
        tags = sorted({match.group(1).lower() for match in TAG_RE.finditer(content)})
        title = path.stem
        note_id = normalize_note_name(title)
        notes.append(
            Note(
                note_id=note_id,
                title=title,
                path=str(path),
                content=content,
                tags=tags,
                links=links,
                tokens=tokenize(f"{title}\n{content}"),
            )
        )
    attach_backlinks(notes)
    return notes


def attach_backlinks(notes: list[Note]) -> None:
    backlinks: dict[str, list[str]] = defaultdict(list)
    for note in notes:
        for target in note.links:
            backlinks[target].append(note.note_id)
    for note in notes:
        note.backlinks = sorted(set(backlinks.get(note.note_id, [])))
