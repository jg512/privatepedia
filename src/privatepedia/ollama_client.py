from __future__ import annotations

import json
import socket
import urllib.error
import urllib.request

from .config import LLMConfig


SYSTEM_PROMPT = """You are a local-first note synthesis assistant.
Use only the retrieved evidence provided by the user.
Do not invent facts not present in the evidence.
Return strict JSON with keys:
- grounded_answer: concise synthesis grounded in the notes
- reasoning_summary: short explanation of how the notes connect, without hidden chain-of-thought
- follow_up_questions: array of 1 to 3 useful next questions
If evidence is insufficient, say so clearly in grounded_answer."""


def _post_json(url: str, payload: dict, llm_config: LLMConfig) -> dict:
    body = json.dumps(payload).encode("utf-8")
    request = urllib.request.Request(
        url=url,
        data=body,
        headers={
            "Content-Type": "application/json",
            "Authorization": f"Bearer {llm_config.api_key}",
        },
        method="POST",
    )
    with urllib.request.urlopen(request, timeout=llm_config.timeout_seconds) as response:
        return json.loads(response.read().decode("utf-8"))


def check_llm(llm_config: LLMConfig) -> dict:
    request = urllib.request.Request(
        url=f"{llm_config.base_url.rstrip('/')}/models",
        headers={"Authorization": f"Bearer {llm_config.api_key}"},
        method="GET",
    )
    try:
        with urllib.request.urlopen(request, timeout=llm_config.timeout_seconds) as response:
            raw = json.loads(response.read().decode("utf-8"))
        models = [item.get("id") for item in raw.get("data", []) if item.get("id")]
        return {
            "ok": True,
            "base_url": llm_config.base_url,
            "model": llm_config.model,
            "available_models": models,
        }
    except (urllib.error.URLError, json.JSONDecodeError) as exc:
        return {
            "ok": False,
            "base_url": llm_config.base_url,
            "model": llm_config.model,
            "error": str(exc),
        }


def generate_answer(query: str, evidence: list[dict], llm_config: LLMConfig) -> dict | None:
    if not llm_config.enabled:
        return None
    payload = {
        "model": llm_config.model,
        "temperature": llm_config.temperature,
        "messages": [
            {"role": "system", "content": SYSTEM_PROMPT},
            {
                "role": "user",
                "content": json.dumps(
                    {
                        "question": query,
                        "evidence": [
                            {
                                "title": item["title"],
                                "path": item["path"],
                                "tags": item["tags"],
                                "snippet": item["snippet"],
                            }
                            for item in evidence
                        ],
                    }
                ),
            },
        ],
        "response_format": {"type": "json_object"},
    }
    try:
        raw = _post_json(f"{llm_config.base_url.rstrip('/')}/chat/completions", payload, llm_config)
        content = raw["choices"][0]["message"]["content"]
        return json.loads(content)
    except (urllib.error.URLError, TimeoutError, socket.timeout, KeyError, IndexError, json.JSONDecodeError):
        return {
            "grounded_answer": "The local Ollama model did not return a usable response in time. Review the retrieved evidence directly or increase llm.timeout_seconds.",
            "reasoning_summary": "LLM synthesis failed or timed out, so only retrieval results are trustworthy here.",
            "follow_up_questions": [],
        }
