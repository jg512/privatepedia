from __future__ import annotations


def format_compact_answer(result: dict) -> str:
    lines: list[str] = []
    generated = result.get("generated")
    evidence = result.get("evidence", [])

    if generated and generated.get("grounded_answer"):
        lines.append(generated["grounded_answer"].strip())
    elif result.get("retrieved_summary"):
        lines.append(result["retrieved_summary"].strip())
    else:
        lines.append("I could not find enough support in the vault to answer confidently.")

    if evidence:
        lines.append("")
        lines.append("Sources:")
        for item in evidence[:3]:
            lines.append(f"- {item['title']} ({item['path']})")

    missing = result.get("missing_links", [])
    if missing:
        lines.append("")
        lines.append("Possible missing link:")
        lines.append(f"- {missing[0]['from']} -> {missing[0]['to']}")

    follow_ups = generated.get("follow_up_questions", []) if generated else []
    if follow_ups:
        lines.append("")
        lines.append("Next:")
        for item in follow_ups[:2]:
            lines.append(f"- {item}")

    return "\n".join(lines).strip()
