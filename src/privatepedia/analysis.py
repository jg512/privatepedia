from __future__ import annotations

from collections import Counter


def summarize_connections(results: list[dict]) -> str:
    if not results:
        return "No supporting notes were retrieved."
    tag_counts = Counter()
    link_counts = Counter()
    for result in results:
        tag_counts.update(result["tags"])
        link_counts.update(result["links"])
    top_tags = ", ".join(tag for tag, _ in tag_counts.most_common(4)) or "no repeated tags"
    top_links = ", ".join(link for link, _ in link_counts.most_common(4)) or "no repeated linked notes"
    return (
        f"Shared themes appear around {top_tags}. "
        f"Frequently referenced notes include {top_links}."
    )


def suggest_related_notes(results: list[dict]) -> list[dict]:
    suggestions = []
    seen = {result["note_id"] for result in results}
    related = Counter()
    for result in results:
        related.update(result["links"])
        related.update(result["backlinks"])
    for note_id, count in related.most_common(8):
        if note_id in seen:
            continue
        suggestions.append({"note_id": note_id, "strength": count})
    return suggestions[:5]


def suggest_missing_links(results: list[dict]) -> list[dict]:
    suggestions: list[dict] = []
    for idx, left in enumerate(results):
        left_tags = set(left["tags"])
        left_links = set(left["links"])
        left_tokens = set(left["title"].lower().split())
        for right in results[idx + 1 :]:
            if right["note_id"] in left_links or left["note_id"] in set(right["links"]):
                continue
            overlap = len(left_tags.intersection(right["tags"])) + len(left_tokens.intersection(right["title"].lower().split()))
            if overlap <= 0:
                continue
            suggestions.append(
                {
                    "from": left["title"],
                    "to": right["title"],
                    "reason": f"Shared tags or title terms suggest a missing connection (overlap={overlap}).",
                }
            )
    return suggestions[:5]
