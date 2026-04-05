# Privatepedia

Privatepedia is a local-first Obsidian knowledge explorer. It indexes Markdown notes, understands Obsidian links, tags, and backlinks, retrieves relevant context with hybrid search, and optionally asks a local Ollama model to synthesize grounded answers.

The project is built for transparency:

- Retrieval is explicit and inspectable.
- Answers are grounded in cited notes.
- Retrieved evidence is kept separate from generated synthesis.
- Related-note and missing-link suggestions are exposed alongside answers.
- Everything runs locally against your own vault.

## Features

- Hybrid retrieval:
  - BM25-style keyword scoring
  - Lightweight semantic similarity from hashed local vectors
  - Structural signals from links, backlinks, and tags
- Obsidian-aware parsing:
  - Wikilinks like `[[Note]]` and `[[Note|Alias]]`
  - Tags like `#topic`
  - Backlink and outgoing-link analysis
- Grounded exploration:
  - Evidence snippets with explicit note references
  - Compact or full query modes
  - Related-note and missing-link suggestions
- Daily-note capture:
  - Append a summary directly into your vault
  - Auto-reindex after capture

## Quick Start

1. Copy the example config:

```bash
cp config.example.json config.json
```

2. Update `config.json`:
   set `vault_path` to your Obsidian vault
   set `llm.model` to the Ollama model you want to use
   relative paths are resolved from the config file location

3. Pull the local model:

```bash
ollama pull qwen2:0.5b
```

4. Check Ollama connectivity:

```bash
python3 run_privatepedia.py --config config.json llm-check
```

5. Build the note index:

```bash
python3 run_privatepedia.py --config config.json index
```

6. Ask a compact grounded question:

```bash
python3 run_privatepedia.py --config config.json ask "What is in my vault?"
```

7. Launch the local UI:

```bash
python3 run_privatepedia.py --config config.json serve
```

Open `http://127.0.0.1:8787`.

## CLI

```bash
python3 run_privatepedia.py --help
```

Available commands:

- `index`: build the local note index
- `query`: return full structured JSON with evidence and scores
- `ask`: return a compact grounded answer
- `capture-day`: append a daily summary into the vault
- `llm-check`: verify Ollama connectivity and visible models
- `serve`: run the local web UI

## Configuration

Main settings in `config.json`:

- `vault_path`: path to your Obsidian vault
- `index_path`: path for the generated JSON index
- `retrieval.top_k`: number of retrieved notes
- `retrieval.keyword_weight`: keyword relevance weight
- `retrieval.semantic_weight`: semantic similarity weight
- `retrieval.structure_weight`: Obsidian graph signal weight
- `llm.enabled`: enable or disable Ollama synthesis
- `llm.base_url`: Ollama OpenAI-compatible endpoint, typically `http://127.0.0.1:11434/v1`
- `llm.model`: local Ollama model name
- `journal.daily_folder`: folder used for captured daily notes
- `journal.auto_reindex`: rebuild the index after capture

## Ollama Notes

Privatepedia uses Ollama's OpenAI-compatible API. Official docs:

- https://docs.ollama.com/api/introduction
- https://docs.ollama.com/api/openai-compatibility

If responses are slow on older hardware, increase `llm.timeout_seconds` in `config.json` or run `query` instead of `ask` to inspect retrieval without waiting for the model.

## Limitations

- The semantic retriever is intentionally lightweight and dependency-free; it prioritizes explainability over state-of-the-art ranking quality.
- Ollama must be running locally and have the configured model pulled.
- Larger vaults may benefit from incremental indexing, chunk-level retrieval, or stronger local embeddings, which are not included in this initial version.
