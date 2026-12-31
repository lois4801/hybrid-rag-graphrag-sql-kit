"""Zero-dependency Hybrid RAG, In-Memory Entity GraphRAG, and Guarded Read-Only SQLite Text-to-SQL."""

from .audit import run_audit
from .graph_rag import InMemoryGraphRAG
from .guarded_sql import GuardedSQLiteExecutor
from .hybrid_rag import BM25Index, HybridRetriever, TfIdfCosineIndex, tokenize
from .schemas import (
    DocumentChunk,
    GraphEntity,
    GraphQueryResult,
    GraphRelation,
    RetrievalHit,
    SqlExecutionResult,
    SqlSafetyVerdict,
)

__version__ = "0.1.0"
__all__ = [
    "__version__",
    "BM25Index",
    "DocumentChunk",
    "GraphEntity",
    "GraphQueryResult",
    "GraphRelation",
    "GuardedSQLiteExecutor",
    "HybridRetriever",
    "InMemoryGraphRAG",
    "RetrievalHit",
    "SqlExecutionResult",
    "SqlSafetyVerdict",
    "TfIdfCosineIndex",
    "run_audit",
    "tokenize",
]
