"""End-to-end audit runner verifying Hybrid RAG, GraphRAG Cypher export, and Guarded SQLite."""

from __future__ import annotations

import sqlite3
from typing import Any

from .graph_rag import InMemoryGraphRAG
from .guarded_sql import GuardedSQLiteExecutor
from .hybrid_rag import HybridRetriever
from .schemas import DocumentChunk, GraphEntity, GraphRelation, SqlSafetyVerdict


def run_audit() -> dict[str, Any]:
    retriever = HybridRetriever(rrf_k=60)
    retriever.index([
        DocumentChunk(doc_id="route-7", text="Route 7 runs every 15 minutes from Halifax Terminal.", language="en"),
        DocumentChunk(doc_id="route-7b", text="Route 7B evening express departs Halifax every 30 minutes.", language="en"),
        DocumentChunk(doc_id="route-10", text="La ligne 10 dessert l'universite Dalhousie avec tarif reduit.", language="fr"),
    ])
    hits = retriever.search("Route 7 Halifax Terminal 15 minutes", top_k=2)

    graph = InMemoryGraphRAG()
    graph.add_entity(GraphEntity(entity_id="st-1", label="Station", name="Halifax Terminal"))
    graph.add_entity(GraphEntity(entity_id="rt-7", label="Route", name="Route 7"))
    graph.add_entity(GraphEntity(entity_id="zn-a", label="Zone", name="Downtown Core"))
    graph.add_relation(GraphRelation(source_id="st-1", target_id="rt-7", rel_type="SERVES"))
    graph.add_relation(GraphRelation(source_id="rt-7", target_id="zn-a", rel_type="PASSES_THROUGH"))
    graph_res = graph.query("Halifax Terminal zone", max_hops=2)

    conn = sqlite3.connect(":memory:")
    conn.execute("CREATE TABLE routes (id INTEGER PRIMARY KEY, name TEXT, on_time_pct REAL)")
    conn.execute("INSERT INTO routes VALUES (1, 'Route 7', 96.4), (2, 'Route 10', 92.1)")
    conn.commit()
    sql_exec = GuardedSQLiteExecutor(conn, max_rows=20)
    ok_res = sql_exec.execute("SELECT name, on_time_pct FROM routes ORDER BY on_time_pct DESC")
    blocked_drop = sql_exec.execute("DROP TABLE routes")
    blocked_del = sql_exec.execute("DELETE FROM routes WHERE id = 1")
    blocked_pragma = sql_exec.execute("PRAGMA table_info(routes)")

    passed = (
        len(hits) >= 1
        and hits[0].doc_id == "route-7"
        and len(graph_res.matched_entities) == 3
        and "MATCH p = (src)-[r*1..2]-(dst)" in graph_res.cypher_query
        and ok_res.verdict == SqlSafetyVerdict.ALLOWED
        and ok_res.row_count == 2
        and blocked_drop.verdict == SqlSafetyVerdict.BLOCKED
        and blocked_del.verdict == SqlSafetyVerdict.BLOCKED
        and blocked_pragma.verdict == SqlSafetyVerdict.BLOCKED
    )
    return {
        "suite": "hybrid-rag-graphrag-sql-kit",
        "passed": passed,
        "hybrid_rag": {
            "top_hit": hits[0].doc_id if hits else None,
            "rrf_score": hits[0].rrf_score if hits else 0.0,
            "hit_count": len(hits),
        },
        "graph_rag": {
            "entities_reached": len(graph_res.matched_entities),
            "context_paths": list(graph_res.context_paths),
            "cypher_query": graph_res.cypher_query,
        },
        "guarded_sql": {
            "select_allowed": ok_res.verdict == SqlSafetyVerdict.ALLOWED,
            "rows_returned": ok_res.row_count,
            "mutations_blocked": 3 if all(
                r.verdict == SqlSafetyVerdict.BLOCKED for r in (blocked_drop, blocked_del, blocked_pragma)
            ) else 0,
        },
    }
