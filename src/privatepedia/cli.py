from __future__ import annotations

import argparse
import json
import sys
from datetime import date

from .capture import append_daily_summary
from .config import load_config
from .engine import run_compact_query, run_query
from .indexer import build_index
from .ollama_client import check_llm
from .server import serve


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Privatepedia: local-first Obsidian knowledge explorer")
    parser.add_argument("--config", default="config.json", help="Path to config JSON")
    subparsers = parser.add_subparsers(dest="command", required=True)

    subparsers.add_parser("index", help="Build the local note index")

    query_parser = subparsers.add_parser("query", help="Run a grounded query against the note index")
    query_parser.add_argument("query", help="Question or topic to retrieve")

    ask_parser = subparsers.add_parser("ask", help="Return a compact grounded answer")
    ask_parser.add_argument("query", nargs="?", help="Question or topic to retrieve")
    ask_parser.add_argument("--stdin", action="store_true", help="Read the question from stdin")

    capture_parser = subparsers.add_parser("capture-day", help="Append a daily summary into the vault")
    capture_parser.add_argument("summary", nargs="?", help="Daily summary text")
    capture_parser.add_argument("--stdin", action="store_true", help="Read the summary from stdin")
    capture_parser.add_argument("--date", default=date.today().isoformat(), help="Entry date in YYYY-MM-DD")
    capture_parser.add_argument("--source", help="Override source label")
    capture_parser.add_argument("--tags", nargs="*", default=[], help="Optional tags without # prefix")

    subparsers.add_parser("llm-check", help="Check local LLM connectivity and list available models")

    serve_parser = subparsers.add_parser("serve", help="Run the local web UI")
    serve_parser.add_argument("--host", default="127.0.0.1")
    serve_parser.add_argument("--port", type=int, default=8787)
    return parser


def _resolve_text_argument(value: str | None, use_stdin: bool, label: str) -> str:
    if use_stdin:
        text = sys.stdin.read().strip()
    else:
        text = (value or "").strip()
    if not text:
        raise SystemExit(f"{label} is required")
    return text


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    config = load_config(args.config)

    if args.command == "index":
        index = build_index(config.vault_path, config.index_path)
        print(json.dumps({"status": "ok", "note_count": index["note_count"], "index_path": str(config.index_path)}, indent=2))
        return 0

    if args.command == "query":
        result = run_query(args.query, config)
        print(json.dumps(result, indent=2))
        return 0

    if args.command == "ask":
        query = _resolve_text_argument(args.query, args.stdin, "query")
        print(run_compact_query(query, config))
        return 0

    if args.command == "capture-day":
        summary = _resolve_text_argument(args.summary, args.stdin, "summary")
        result = append_daily_summary(
            config,
            summary,
            entry_date=date.fromisoformat(args.date),
            source=args.source,
            tags=args.tags,
        )
        print(json.dumps(result, indent=2))
        return 0

    if args.command == "llm-check":
        print(json.dumps(check_llm(config.llm), indent=2))
        return 0

    if args.command == "serve":
        serve(config, args.host, args.port)
        return 0

    parser.print_help(sys.stderr)
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
