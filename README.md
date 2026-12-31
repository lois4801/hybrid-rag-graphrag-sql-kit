<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/hero-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="assets/hero-light.svg">
  <img src="assets/hero-light.svg" alt="hybrid-rag-graphrag-sql-kit — Hybrid RAG, Entity GraphRAG, and Guarded Read-Only SQLite" width="1000">
</picture>

<br/>

[![CI](https://github.com/lois4801/hybrid-rag-graphrag-sql-kit/actions/workflows/ci.yml/badge.svg?style=flat-square)](https://github.com/lois4801/hybrid-rag-graphrag-sql-kit/actions/workflows/ci.yml)
![Python](https://img.shields.io/badge/python-3.10%2B-047857?style=flat-square)
![Dependencies](https://img.shields.io/badge/dependencies-0%20runtime-0369A1?style=flat-square)
![License](https://img.shields.io/badge/license-MIT-334155?style=flat-square)
[![Live Apps](https://img.shields.io/badge/Live%20Apps-Wayline%20%26%20Locentra-0F766E?style=flat-square)](https://wayline.lodeeka.com)

<p>A zero-dependency Python package for <strong>Hybrid Retrieval-Augmented Generation (RAG)</strong> (Okapi BM25 + Term Frequency-Inverse Document Frequency (TF-IDF) Cosine + Reciprocal Rank Fusion (RRF)), <strong>In-Memory Entity GraphRAG with Cypher Export</strong>, and <strong>Guarded Read-Only SQLite Text-to-SQL</strong>.</p>

</div>

<img src="assets/divider.svg" alt="" width="100%">

> [!TIP]
> **Recruiter quick check:** inspect the 4 scoped [Merged Pull Requests](https://github.com/lois4801/hybrid-rag-graphrag-sql-kit/pulls?q=is%3Apr+is%3Amerged), confirm Continuous Integration (CI) is green on Python 3.11 & 3.12, then visit [Wayline AI](https://wayline.lodeeka.com) and [Locentra AI](https://locentra.lodeeka.com) to see these retrieval and guarded SQL patterns running live.

## 1. What This Repository Is For (Plain English)

Production Artificial Intelligence (AI) systems rarely rely on a single search method. Keyword search misses synonyms, vector search misses exact route numbers or policy codes, flat text misses multi-hop entity relationships, and unguarded Text-to-SQL risks accidental data deletion.

`hybrid-rag-graphrag-sql-kit` packages three complementary retrieval layers into one clean, auditable, zero-dependency Python library:

1. **Hybrid RAG (`BM25 + TF-IDF Cosine + RRF`)**: Combines exact keyword precision (preserving numeric identifiers across English and French) with vector similarity via Reciprocal Rank Fusion.
2. **In-Memory Entity GraphRAG + Cypher Export**: Traverses directed entity-relationship subgraphs (1–2 hops) and exports portable read-only Cypher queries for graph databases.
3. **Guarded Read-Only SQLite Text-to-SQL**: Enforces both token-level SQL allowlisting (`SELECT` / `WITH` only, blocking `DROP`, `DELETE`, `UPDATE`, `INSERT`, `PRAGMA`, comments, and multi-statement injection) and SQLite `PRAGMA query_only = ON`.

---

## 2. Workflow Process (Animated Visual)

<div align="center">
  <img src="assets/workflow-process.gif" alt="Hybrid RAG, Entity GraphRAG, and Guarded SQLite Workflow Process" width="900">
</div>

**Plain-English Explanation:** When a user asks a question in **Wayline AI**, the text is normalized and tokenized across English and French while preserving exact numbers (like Route 7 or 15 minutes). The query is scored in parallel by **BM25** and **TF-IDF Cosine**, then fused into one deterministic ranking with **Reciprocal Rank Fusion (RRF)**. For relationship questions, **Entity GraphRAG** expands connected stations, routes, and zones and exports a clean Cypher query. For structured analytics in **Locentra AI**, the **Guarded SQLite Executor** verifies the query is strictly read-only before returning rows—blocking any destructive statement before it touches the database.

---

## 3. Architecture & Data Flow (Animated Visual)

<div align="center">
  <img src="assets/architecture-data-flow.gif" alt="Hybrid RAG, GraphRAG, and Guarded SQLite Architecture and Data Flow" width="900">
</div>

**Plain-English Explanation:** Operational documents from **Wayline AI** and relational tables from **Locentra AI** enter separate, purpose-built pipelines. Unstructured chunks feed the dual BM25 + TF-IDF indexers; structured entities feed the in-memory knowledge graph; and SQLite tables sit behind a strict safety gate (`PRAGMA query_only = ON` plus keyword and multi-statement blocking). Finally, the Command-Line Interface (CLI) audit runner verifies all three subsystems end-to-end and outputs a machine-readable JSON report (exit code `0` on pass, `2` on failure).

---

## 4. Where It Is Applied in the Live Lodeeka Suite

> [!IMPORTANT]
> This public repository contains the generic, zero-dependency retrieval and SQL safety primitives. Private commercial Lodeeka application source code is not included here.

| Live Lodeeka App | Role in Ecosystem | How This Layer Applies | Live URL |
| --- | --- | --- | --- |
| **Wayline AI** | Bilingual AI Concierge | Hybrid BM25 + TF-IDF cosine + RRF retrieval with numeric EN/FR token preservation for grounded transit & policy responses. | [wayline.lodeeka.com](https://wayline.lodeeka.com) |
| **Locentra AI** | Business Intelligence & ML | In-memory Entity GraphRAG with Cypher export (`/api/graphrag/query`, `/api/graphrag/cypher`) and guarded read-only Text-to-SQL (`/api/analytics/text-to-sql`). | [locentra.lodeeka.com](https://locentra.lodeeka.com) |
| **Jay Lois Portfolio Hub** | Live Engineering Showcase | Full architecture diagrams, role-aligned proof matrix, and interactive demos. | [engrjaylois.lodeeka.com](https://engrjaylois.lodeeka.com) |

---

## 5. Quickstart & Sample Audit Output

```bash
pip install -e ".[dev]"
pytest -v
rag-sql-kit audit
```

<details>
<summary><strong>Click to inspect sample JSON audit report emitted by <code>rag-sql-kit audit</code></strong></summary>

```json
{
  "suite": "hybrid-rag-graphrag-sql-kit",
  "passed": true,
  "hybrid_rag": {
    "top_hit": "route-7",
    "rrf_score": 0.032787,
    "hit_count": 2
  },
  "graph_rag": {
    "entities_reached": 3,
    "context_paths": [
      "(Halifax Terminal)-[:SERVES]->(Route 7)",
      "(Route 7)-[:PASSES_THROUGH]->(Downtown Core)"
    ],
    "cypher_query": "MATCH p = (src)-[r*1..2]-(dst) WHERE src.entity_id IN ['st-1'] RETURN src, r, dst LIMIT 50;"
  },
  "guarded_sql": {
    "select_allowed": true,
    "rows_returned": 2,
    "mutations_blocked": 3
  }
}
```

</details>

---

## 6. Design Decisions, Tradeoffs & Known Limitations

- **Zero runtime dependencies by design**: Keeping BM25, TF-IDF cosine, RRF, BFS GraphRAG, and SQLite guards in pure Python makes behavior 100% deterministic in Continuous Integration (CI) without GPU or external vector-database requirements.
- **Defense-in-depth SQLite protection**: Rather than trusting a single regex, `GuardedSQLiteExecutor` combines strict token allowlisting, comment/multi-statement rejection, and SQLite's native `PRAGMA query_only = ON`.
- **Honest scope note**: The TF-IDF cosine scorer and in-memory Entity GraphRAG are designed for fast, inspectable local/edge workloads and Cypher query generation; large-scale enterprise corpora (>1M chunks) should swap in an external dense embedding index and managed Neo4j cluster behind the same interfaces.

---

## 7. Logical Pull Request (PR) Breakdown

| PR | Branch | Scope | Link |
| --- | --- | --- | --- |
| **PR #1** | `feat/core-schemas` | Typed dataclasses, `SqlSafetyVerdict` enum, and strict boundary validation | [View PR #1](https://github.com/lois4801/hybrid-rag-graphrag-sql-kit/pull/1) |
| **PR #2** | `feat/core-engine` | BM25 + TF-IDF Cosine + RRF, Entity GraphRAG + Cypher export, and Guarded SQLite executor | [View PR #2](https://github.com/lois4801/hybrid-rag-graphrag-sql-kit/pull/2) |
| **PR #3** | `feat/cli-and-audit` | End-to-end JSON audit runner, `rag-sql-kit` CLI entrypoint, and integration tests | [View PR #3](https://github.com/lois4801/hybrid-rag-graphrag-sql-kit/pull/3) |
| **PR #4** | `docs/animated-readme-and-architecture` | Dark/Light animated SVG hero banners, 2 studio-grade animated GIFs, and executive README | [View PR #4](https://github.com/lois4801/hybrid-rag-graphrag-sql-kit/pull/4) |
