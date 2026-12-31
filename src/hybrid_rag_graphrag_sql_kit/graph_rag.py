"""In-memory Entity GraphRAG store with multi-hop traversal and portable Cypher export."""

from __future__ import annotations

import re
from collections import deque

from .hybrid_rag import tokenize
from .schemas import GraphEntity, GraphQueryResult, GraphRelation


def _safe_cypher_ident(value: str) -> str:
    cleaned = re.sub(r"[^A-Za-z0-9_]", "_", value.strip())
    if not cleaned or cleaned[0].isdigit():
        cleaned = f"N_{cleaned}"
    return cleaned


class InMemoryGraphRAG:
    """Lightweight entity-relationship graph for multi-hop RAG context and Cypher export."""

    def __init__(self) -> None:
        self._entities: dict[str, GraphEntity] = {}
        self._outgoing: dict[str, list[GraphRelation]] = {}
        self._incoming: dict[str, list[GraphRelation]] = {}

    def add_entity(self, entity: GraphEntity) -> None:
        self._entities[entity.entity_id] = entity
        self._outgoing.setdefault(entity.entity_id, [])
        self._incoming.setdefault(entity.entity_id, [])

    def add_relation(self, relation: GraphRelation) -> None:
        if relation.source_id not in self._entities or relation.target_id not in self._entities:
            raise KeyError("Both source_id and target_id must exist before adding a relation")
        self._outgoing[relation.source_id].append(relation)
        self._incoming[relation.target_id].append(relation)

    def export_cypher(self, entity_ids: list[str], max_hops: int = 2) -> str:
        """Generate a portable, read-only Cypher query for Neo4j or compatible graph engines."""
        if not entity_ids:
            return "MATCH (n) RETURN n LIMIT 10;"
        escaped_ids = ", ".join(f"'{eid.replace(chr(39), '')}'" for eid in entity_ids)
        hops = max(1, min(max_hops, 4))
        return (
            f"MATCH p = (src)-[r*1..{hops}]-(dst) "
            f"WHERE src.entity_id IN [{escaped_ids}] "
            f"RETURN src, r, dst LIMIT 50;"
        )

    def query(self, question: str, max_hops: int = 2) -> GraphQueryResult:
        q_tokens = set(tokenize(question))
        seeds: list[GraphEntity] = []
        for ent in self._entities.values():
            ent_tokens = set(tokenize(f"{ent.name} {ent.label} {' '.join(str(v) for v in ent.properties.values())}"))
            if q_tokens & ent_tokens:
                seeds.append(ent)
        seeds.sort(key=lambda e: e.entity_id)

        visited_entities: dict[str, GraphEntity] = {e.entity_id: e for e in seeds}
        collected_relations: list[GraphRelation] = []
        seen_rel_keys: set[tuple[str, str, str]] = set()
        queue: deque[tuple[str, int]] = deque((e.entity_id, 0) for e in seeds)

        while queue:
            curr_id, depth = queue.popleft()
            if depth >= max_hops:
                continue
            for rel in self._outgoing.get(curr_id, []) + self._incoming.get(curr_id, []):
                key = (rel.source_id, rel.target_id, rel.rel_type)
                if key not in seen_rel_keys:
                    seen_rel_keys.add(key)
                    collected_relations.append(rel)
                neighbor = rel.target_id if rel.source_id == curr_id else rel.source_id
                if neighbor not in visited_entities:
                    visited_entities[neighbor] = self._entities[neighbor]
                    queue.append((neighbor, depth + 1))

        context_paths = tuple(
            f"({self._entities[r.source_id].name})-[:{_safe_cypher_ident(r.rel_type)}]->({self._entities[r.target_id].name})"
            for r in collected_relations
        )
        cypher = self.export_cypher([e.entity_id for e in seeds], max_hops=max_hops)
        return GraphQueryResult(
            query=question,
            matched_entities=tuple(visited_entities.values()),
            relations=tuple(collected_relations),
            context_paths=context_paths,
            cypher_query=cypher,
        )
