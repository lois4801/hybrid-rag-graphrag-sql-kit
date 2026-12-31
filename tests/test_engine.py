import sqlite3

from hybrid_rag_graphrag_sql_kit.graph_rag import InMemoryGraphRAG
from hybrid_rag_graphrag_sql_kit.guarded_sql import GuardedSQLiteExecutor
from hybrid_rag_graphrag_sql_kit.hybrid_rag import HybridRetriever
from hybrid_rag_graphrag_sql_kit.schemas import (
    DocumentChunk,
    GraphEntity,
    GraphRelation,
    SqlSafetyVerdict,
)


def test_hybrid_retriever_en_fr_and_numeric_fusion() -> None:
    retriever = HybridRetriever(rrf_k=60)
    retriever.index([
        DocumentChunk(doc_id="route-7", text="Route 7 runs every 15 minutes from Halifax Terminal.", language="en"),
        DocumentChunk(doc_id="route-10", text="La ligne 10 dessert l'universite Dalhousie avec tarif reduit.", language="fr"),
        DocumentChunk(doc_id="route-7b", text="Route 7B evening express departs Halifax every 30 minutes.", language="en"),
        DocumentChunk(doc_id="fare-policy", text="Standard fare is 3.00 CAD with 90-minute transfer window.", language="en"),
    ])
    hits = retriever.search("Route 7 Halifax Terminal 15 minutes", top_k=2)
    assert len(hits) == 2
    assert hits[0].doc_id == "route-7"
    assert hits[0].rrf_score > hits[1].rrf_score

    fr_hits = retriever.search("ligne 10 universite tarif", top_k=1)
    assert fr_hits[0].doc_id == "route-10"


def test_graph_rag_multihop_and_cypher_export() -> None:
    graph = InMemoryGraphRAG()
    graph.add_entity(GraphEntity(entity_id="st-1", label="Station", name="Halifax Terminal"))
    graph.add_entity(GraphEntity(entity_id="rt-7", label="Route", name="Route 7"))
    graph.add_entity(GraphEntity(entity_id="zn-a", label="Zone", name="Downtown Core"))
    graph.add_relation(GraphRelation(source_id="st-1", target_id="rt-7", rel_type="SERVES"))
    graph.add_relation(GraphRelation(source_id="rt-7", target_id="zn-a", rel_type="PASSES_THROUGH"))

    res = graph.query("Which zone does Halifax Terminal connect to?", max_hops=2)
    entity_ids = {e.entity_id for e in res.matched_entities}
    assert {"st-1", "rt-7", "zn-a"} <= entity_ids
    assert "MATCH p = (src)-[r*1..2]-(dst)" in res.cypher_query
    assert any("SERVES" in p for p in res.context_paths)


def test_guarded_sqlite_blocks_mutations_and_allows_select() -> None:
    conn = sqlite3.connect(":memory:")
    conn.execute("CREATE TABLE routes (id INTEGER PRIMARY KEY, name TEXT, on_time_pct REAL)")
    conn.execute("INSERT INTO routes VALUES (1, 'Route 7', 96.4), (2, 'Route 10', 92.1)")
    conn.commit()

    executor = GuardedSQLiteExecutor(conn, max_rows=10)
    ok = executor.execute("SELECT name, on_time_pct FROM routes ORDER BY on_time_pct DESC")
    assert ok.verdict == SqlSafetyVerdict.ALLOWED
    assert ok.row_count == 2
    assert ok.rows[0][0] == "Route 7"

    for bad_sql in [
        "DROP TABLE routes",
        "DELETE FROM routes WHERE id = 1",
        "UPDATE routes SET on_time_pct = 0",
        "INSERT INTO routes VALUES (3, 'Hack', 0)",
        "PRAGMA table_info(routes)",
        "SELECT * FROM routes; DROP TABLE routes",
        "SELECT * FROM routes -- comment",
    ]:
        blocked = executor.execute(bad_sql)
        assert blocked.verdict == SqlSafetyVerdict.BLOCKED
        assert blocked.blocked_reason is not None
