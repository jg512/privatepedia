from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path


@dataclass(slots=True)
class RetrievalConfig:
    top_k: int = 6
    keyword_weight: float = 0.45
    semantic_weight: float = 0.35
    structure_weight: float = 0.20
    snippet_chars: int = 320


@dataclass(slots=True)
class LLMConfig:
    enabled: bool = False
    base_url: str = "http://127.0.0.1:11434/v1"
    model: str = "llama3.2"
    api_key: str = "ollama"
    timeout_seconds: float = 30.0
    temperature: float = 0.2


@dataclass(slots=True)
class JournalConfig:
    daily_folder: str = "Daily"
    template_heading: str = "Daily Summary"
    source_label: str = "Local capture"
    auto_reindex: bool = True


@dataclass(slots=True)
class AppConfig:
    vault_path: Path
    index_path: Path
    retrieval: RetrievalConfig
    llm: LLMConfig
    journal: JournalConfig


def load_config(path: str | Path) -> AppConfig:
    config_path = Path(path).expanduser().resolve()
    raw = json.loads(config_path.read_text(encoding="utf-8"))
    retrieval = RetrievalConfig(**raw.get("retrieval", {}))
    llm = LLMConfig(**raw.get("llm", {}))
    journal = JournalConfig(**raw.get("journal", {}))
    vault_path_raw = Path(raw["vault_path"]).expanduser()
    if not vault_path_raw.is_absolute():
        vault_path = (config_path.parent / vault_path_raw).resolve()
    else:
        vault_path = vault_path_raw.resolve()
    index_path = (config_path.parent / raw.get("index_path", "./data/index.json")).resolve()
    return AppConfig(vault_path=vault_path, index_path=index_path, retrieval=retrieval, llm=llm, journal=journal)
