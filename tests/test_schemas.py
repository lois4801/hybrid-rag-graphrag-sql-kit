import pytest

from hybrid_rag_graphrag_sql_kit.schemas import (
    DocumentChunk,
    GraphEntity,
    GraphRelation,
    RetrievalHit,
    SqlExecutionResult,
    SqlSafetyVerdict,
)


def test_document_chunk_validation() -> None:
    doc = DocumentChunk(doc_id="route-7", text="Route 7 departs every 15 minutes.", language="en")
    assert doc.doc_id == "route-7"
    with pytest.raises(ValueError, match="doc_id"):
        DocumentChunk(doc_id="  ", text="valid")
    with pytest.raises(ValueError, match="text"):
        DocumentChunk(doc_id="d1", text="")
    with pytest.raises(ValueError, match="language"):
        DocumentChunk(doc_id="d1", text="valid", language="de")


def test_retrieval_hit_and_graph_validation() -> None:
    hit = RetrievalHit(doc_id="d1", text="hello", bm25_score=1.2, cosine_score=0.8, rrf_score=0.032, rank=1)
    assert hit.rank == 1
    with pytest.raises(ValueError, match="rank"):
        RetrievalHit(doc_id="d1", text="hello", bm25_score=1.0, cosine_score=0.5, rrf_score=0.01, rank=0)

    entity = GraphEntity(entity_id="hub-1", label="Station", name="Halifax Terminal")
    assert entity.label == "Station"
    with pytest.raises(ValueError, match="weight"):
        GraphRelation(source_id="hub-1", target_id="hub-2", rel_type="CONNECTS_TO", weight=0.0)


def test_sql_execution_result_row_count() -> None:
    res = SqlExecutionResult(
        verdict=SqlSafetyVerdict.ALLOWED,
        sql="SELECT id, name FROM routes",
        columns=("id", "name"),
        rows=((1, "Route 7"), (2, "Route 10")),
    )
    assert res.row_count == 2
    blocked = SqlExecutionResult(
        verdict=SqlSafetyVerdict.BLOCKED,
        sql="DROP TABLE routes",
        blocked_reason="Mutation keyword 'DROP' is prohibited",
    )
    assert blocked.row_count == 0
