from __future__ import annotations

from dataclasses import asdict, dataclass, field


@dataclass(slots=True)
class Note:
    note_id: str
    title: str
    path: str
    content: str
    tags: list[str] = field(default_factory=list)
    links: list[str] = field(default_factory=list)
    backlinks: list[str] = field(default_factory=list)
    tokens: list[str] = field(default_factory=list)
    semantic_vector: list[float] = field(default_factory=list)

    def to_dict(self) -> dict:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict) -> "Note":
        return cls(**data)
