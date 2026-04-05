from __future__ import annotations

from datetime import date
from pathlib import Path

from .config import AppConfig
from .indexer import build_index


def daily_note_path(config: AppConfig, entry_date: date) -> Path:
    return config.vault_path / config.journal.daily_folder / f"{entry_date.isoformat()}.md"


def append_daily_summary(
    config: AppConfig,
    summary: str,
    *,
    entry_date: date,
    source: str | None = None,
    tags: list[str] | None = None,
) -> dict:
    note_path = daily_note_path(config, entry_date)
    note_path.parent.mkdir(parents=True, exist_ok=True)
    source_label = source or config.journal.source_label
    normalized_tags = [tag.lstrip("#").strip() for tag in (tags or []) if tag.strip()]
    tag_suffix = ""
    if normalized_tags:
        tag_suffix = "\n\nTags: " + " ".join(f"#{tag}" for tag in normalized_tags)

    if note_path.exists():
        existing = note_path.read_text(encoding="utf-8")
        content = (
            existing.rstrip()
            + "\n\n"
            + f"## {config.journal.template_heading}\n\n{summary.strip()}\n\n"
            + f"Source: {source_label}"
            + tag_suffix
            + "\n"
        )
    else:
        content = (
            f"# {entry_date.isoformat()}\n\n"
            + f"## {config.journal.template_heading}\n\n{summary.strip()}\n\n"
            + f"Source: {source_label}"
            + tag_suffix
            + "\n"
        )
    note_path.write_text(content, encoding="utf-8")

    note_count = None
    if config.journal.auto_reindex:
        note_count = build_index(config.vault_path, config.index_path)["note_count"]

    return {
        "status": "ok",
        "path": str(note_path),
        "indexed": config.journal.auto_reindex,
        "note_count": note_count,
    }
