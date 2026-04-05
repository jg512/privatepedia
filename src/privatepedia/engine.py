from __future__ import annotations

from .analysis import summarize_connections, suggest_missing_links, suggest_related_notes
from .config import AppConfig
from .formatting import format_compact_answer
from .indexer import build_index, load_index
from .ollama_client import generate_answer
from .retrieval import hybrid_retrieve


def run_query(query: str, config: AppConfig) -> dict:
    index = load_index(config.index_path)
    results = hybrid_retrieve(index, query, config.retrieval)
    synthesis = generate_answer(query, results, config.llm)
    return {
        "query": query,
        "evidence": results,
        "retrieved_summary": summarize_connections(results),
        "related_notes": suggest_related_notes(results),
        "missing_links": suggest_missing_links(results),
        "generated": synthesis,
    }


def ensure_index(config: AppConfig) -> None:
    if not config.index_path.exists():
        build_index(config.vault_path, config.index_path)


def run_compact_query(query: str, config: AppConfig) -> str:
    ensure_index(config)
    result = run_query(query, config)
    return format_compact_answer(result)
