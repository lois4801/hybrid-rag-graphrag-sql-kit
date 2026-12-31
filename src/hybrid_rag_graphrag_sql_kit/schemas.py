"""Typed schemas and input validation for Hybrid RAG, GraphRAG, and Guarded SQL."""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Any


class SqlSafetyVerdict(str, Enum):
    """Decision returned by the read-only SQLite safety guard."""

    ALLOWED = "allowed"
    BLOCKED = "blocked"


@dataclass(frozen=True)
class DocumentChunk:
    """Single retrievable text unit indexed by BM25 and TF-IDF engines."""

    doc_id: str
    text: str
    language: str = "en"
    metadata: dict[str, Any] = field(default_factory=dict)

    def __post_init__(self) -> None:
        if not self.doc_id or not self.doc_id.strip():
            raise ValueError("doc_id must be a non-empty string")
        if not self.text or not self.text.strip():
            raise ValueError("text must be a non-empty string")
        if self.language not in {"en", "fr", "multi"}:
            raise ValueError("language must be one of: 'en', 'fr', 'multi'")


@dataclass(frozen=True)
class RetrievalHit:
    """Fused ranking result combining BM25, TF-IDF cosine, and Reciprocal Rank Fusion."""

    doc_id: str
    text: str
    bm25_score: float
    cosine_score: float
    rrf_score: float
    rank: int
    metadata: dict[str, Any] = field(default_factory=dict)

    def __post_init__(self) -> None:
        if self.rank < 1:
            raise ValueError("rank must be >= 1")
        if self.rrf_score < 0.0:
            raise ValueError("rrf_score must be non-negative")


@dataclass(frozen=True)
class GraphEntity:
    """Node inside the in-memory Entity GraphRAG store."""

    entity_id: str
    label: str
    name: str
    properties: dict[str, Any] = field(default_factory=dict)

    def __post_init__(self) -> None:
        if not self.entity_id.strip():
            raise ValueError("entity_id must be non-empty")
        if not self.label.strip():
            raise ValueError("label must be non-empty")
        if not self.name.strip():
            raise ValueError("name must be non-empty")


@dataclass(frozen=True)
class GraphRelation:
    """Directed edge between two entities in the in-memory knowledge graph."""

    source_id: str
    target_id: str
    rel_type: str
    weight: float = 1.0

    def __post_init__(self) -> None:
        if not self.source_id.strip() or not self.target_id.strip():
            raise ValueError("source_id and target_id must be non-empty")
        if not self.rel_type.strip():
            raise ValueError("rel_type must be non-empty")
        if self.weight <= 0.0:
            raise ValueError("weight must be > 0")


@dataclass(frozen=True)
class GraphQueryResult:
    """Structured subgraph context and portable Cypher query exported by GraphRAG."""

    query: str
    matched_entities: tuple[GraphEntity, ...]
    relations: tuple[GraphRelation, ...]
    context_paths: tuple[str, ...]
    cypher_query: str


@dataclass(frozen=True)
class SqlExecutionResult:
    """Result envelope for guarded read-only SQLite Text-to-SQL execution."""

    verdict: SqlSafetyVerdict
    sql: str
    columns: tuple[str, ...] = ()
    rows: tuple[tuple[Any, ...], ...] = ()
    blocked_reason: str | None = None

    @property
    def row_count(self) -> int:
        return len(self.rows)
