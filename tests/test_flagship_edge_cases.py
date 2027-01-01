import sqlite3
import pytest

from hybrid_rag_graphrag_sql_kit.audit import run_audit
from hybrid_rag_graphrag_sql_kit.cli import main as cli_main
from hybrid_rag_graphrag_sql_kit.graph_rag import InMemoryGraphRAG
from hybrid_rag_graphrag_sql_kit.guarded_sql import GuardedSQLiteExecutor
from hybrid_rag_graphrag_sql_kit.hybrid_rag import BM25Index, HybridRetriever, TfIdfCosineIndex, tokenize
from hybrid_rag_graphrag_sql_kit.schemas import DocumentChunk, GraphEntity, GraphRelation


def test_tokenize_lowercases_and_strips_punctuation():
    toks = tokenize("Hybrid-RAG, BM25 & SQL! 2027.")
    assert "hybrid-rag" in toks and "bm25" in toks and "sql" in toks


def test_bm25_and_tfidf_return_ranked_scores():
    docs = [
        DocumentChunk(doc_id="c1", text="vector search and bm25 fusion retrieval"),
        DocumentChunk(doc_id="c2", text="quarterly financial ledger reconciliation"),
    ]
    bm25 = BM25Index()
    bm25.add_documents(docs)
    scores = bm25.score_all("bm25 fusion")
    assert scores["c1"] > scores["c2"]

    tfidf = TfIdfCosineIndex()
    tfidf.add_documents(docs)
    tscores = tfidf.score_all("financial ledger")
    assert tscores["c2"] > tscores["c1"]


def test_hybrid_retriever_top_k_returns_best_match():
    retriever = HybridRetriever()
    retriever.index([
        DocumentChunk(doc_id="d1", text="kubernetes pod autoscaling policy"),
        DocumentChunk(doc_id="d2", text="sql read only query guardrail"),
        DocumentChunk(doc_id="d3", text="graph entity relation traversal"),
    ])
    hits = retriever.search("kubernetes autoscaling", top_k=2)
    assert len(hits) <= 2
    assert hits[0].doc_id == "d1"


def test_graph_rag_add_query_and_export_cypher():
    g = InMemoryGraphRAG()
    g.add_entity(GraphEntity(entity_id="svc-a", label="Service", name="Gateway", properties={"tier": "1"}))
    g.add_entity(GraphEntity(entity_id="db-1", label="Database", name="PrimaryDB", properties={"engine": "postgres"}))
    g.add_relation(GraphRelation(source_id="svc-a", target_id="db-1", rel_type="DEPENDS_ON"))
    res = g.query("Gateway", max_hops=2)
    assert len(res.matched_entities) >= 1
    cypher = g.export_cypher(["svc-a"], max_hops=2)
    assert "MATCH" in cypher or "MERGE" in cypher or "svc-a" in cypher


def test_graph_rag_unknown_entity_returns_empty():
    g = InMemoryGraphRAG()
    res = g.query("nonexistent_entity_xyz", max_hops=1)
    assert len(res.matched_entities) == 0


def test_guarded_sql_blocks_drop_delete_insert_update_pragma():
    for bad in [
        "DROP TABLE items",
        "DELETE FROM items WHERE id = 1",
        "INSERT INTO items VALUES (3, 'gamma')",
        "UPDATE items SET name = 'x'",
        "PRAGMA table_info(items)",
        "SELECT * FROM items; DROP TABLE items",
    ]:
        allowed, reason = GuardedSQLiteExecutor.validate_sql(bad)
        assert allowed is False
        assert reason is not None


def test_guarded_sql_allows_select_and_enforces_row_limit():
    conn = sqlite3.connect(":memory:")
    conn.execute("CREATE TABLE items (id INT, name TEXT)")
    conn.executemany("INSERT INTO items VALUES (?, ?)", [(i, f"item-{i}") for i in range(20)])
    ex = GuardedSQLiteExecutor(conn, max_rows=5)
    res = ex.execute("SELECT id, name FROM items ORDER BY id")
    assert len(res.rows) <= 5


def test_guarded_sql_allows_cte_with_select():
    allowed, _ = GuardedSQLiteExecutor.validate_sql("WITH top_n AS (SELECT n FROM nums WHERE n > 1) SELECT * FROM top_n")
    assert allowed is True


def test_guarded_sql_rejects_empty_statement():
    allowed, _ = GuardedSQLiteExecutor.validate_sql("   ")
    assert allowed is False


def test_run_audit_returns_dict():
    rep = run_audit()
    assert isinstance(rep, dict) and len(rep) > 0


def test_cli_main_runs_cleanly(capsys):
    rc = cli_main([])
    assert rc == 0
    assert len(capsys.readouterr().out.strip()) > 0


def test_bm25_empty_corpus_handles_gracefully():
    assert BM25Index().score_all("anything") == {}


def test_tfidf_empty_corpus_handles_gracefully():
    assert TfIdfCosineIndex().score_all("anything") == {}
