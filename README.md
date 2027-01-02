<div align="center">

<img src="assets/hero-banner.svg" alt="hybrid-rag-graphrag-sql-kit — Starlight Indigo & Rose Quartz" width="1000">

<br/>

[![CI](https://github.com/lois4801/hybrid-rag-graphrag-sql-kit/actions/workflows/ci.yml/badge.svg?style=flat-square)](https://github.com/lois4801/hybrid-rag-graphrag-sql-kit/actions/workflows/ci.yml)
![Python](https://img.shields.io/badge/python-3.10%2B-0F1028?style=flat-square&labelColor=F472B6)
![Dependencies](https://img.shields.io/badge/dependencies-0%20runtime-1E293B?style=flat-square)
![Tests](https://img.shields.io/badge/tests-22%20passing-10B981?style=flat-square)
![License](https://img.shields.io/badge/license-MIT-334155?style=flat-square)

<p><strong>Hybrid RAG, GraphRAG & Guarded SQL Kit</strong> — BM25 + TF-IDF Reciprocal Rank Fusion retrieval, multi-hop in-memory GraphRAG with Cypher export, and read-only AST/regex-guarded SQLite execution.</p>

</div>

---

## 1. Architecture & Workflow Visuals

### Visual 1: Architecture Data Flow

<div align="center">
  <img src="assets/architecture-data-flow.gif" alt="hybrid-rag-graphrag-sql-kit — Architecture Data Flow" width="940">
</div>

**What this visual shows and why it matters:** Routes user questions across three complementary retrieval engines—Hybrid BM25+RRF, Multi-Hop GraphRAG, and Read-Only Guarded SQL—before assembling grounded answers.

### Visual 2: Workflow Process

<div align="center">
  <img src="assets/workflow-process.gif" alt="hybrid-rag-graphrag-sql-kit — Workflow Process" width="940">
</div>

**What this visual shows and why it matters:** Demonstrates query tokenization, reciprocal rank fusion, graph traversal, and SQL write-blocking safeguards.

---

## 2. Why This Matters

Enterprise questions rarely live in one data store: some need keyword+semantic document search, others need multi-hop entity relationships, and quantitative questions need live SQL without risking destructive writes. This kit unifies Hybrid RAG, GraphRAG, and strict read-only Guarded SQL in zero-dependency Python.

---

## 3. Module & Capability Matrix

| Module | Core Primitives | Guarantees & Failure Modes Handled |
| --- | --- | --- |
| `hybrid_rag.py` | BM25Index, TfIdfCosineIndex, HybridRetriever | Lexical + dense-vector cosine scoring fused via Reciprocal Rank Fusion |
| `graph_rag.py` | InMemoryGraphRAG | Entity/relation graph indexing, multi-hop neighborhood queries, and Cypher export |
| `guarded_sql.py` | GuardedSQLiteExecutor | Blocks DDL/DML/PRAGMA/multi-statement injection and enforces strict row caps |
| `audit.py / cli.py` | run_audit, rag-sql-kit CLI | Runs full three-engine verification and emits structured audit JSON |

---

## 4. Quickstart & Runnable Walkthrough

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
pytest -q
rag-sql-kit
```

---

## Multi-Language Implementations (TypeScript, Go, Java, C, C# / .NET 8 & SQLite SQL)

Alongside the primary Python package in `src/`, this repository includes native, zero-dependency domain implementations of **Hybrid Dense + BM25 + GraphRAG RRF Fusion Engine** under `implementations/` so engineering teams can adopt or benchmark the same core logic across polyglot stacks:

| Language / Runtime | Directory | Run / Verification Command |
| :--- | :--- | :--- |
| **TypeScript (Node 24)** | `implementations/typescript/` | `node --test implementations/typescript/index.test.ts` |
| **Go (1.21+)** | `implementations/go/` | `cd implementations/go && go test -v ./...` |
| **Java (21 LTS)** | `implementations/java/` | `cd implementations/java && javac CoreEngine.java CoreEngineTest.java && java CoreEngineTest` |
| **C (C11 / GCC)** | `implementations/c/` | `gcc -std=c11 -Wall -Wextra -Werror implementations/c/core.c implementations/c/test_core.c -lm -o /tmp/test_core && /tmp/test_core` |
| **C# / .NET 8 (xUnit)** | `implementations/csharp/` | `dotnet test implementations/csharp/CoreEngine.csproj` |
| **SQLite SQL** | `implementations/sql/` | `python3 -c "import sqlite3; c=sqlite3.connect(':memory:'); c.executescript(open('implementations/sql/schema.sql').read()); print('SQLite schema & seed OK')"` |

---

## 5. Verification & Quality Summary

| Check | Status | Details |
| --- | --- | --- |
| Automated Test Suite | Passing (`22` tests) | Covers core paths, boundary conditions, failure/recovery, adversarial inputs, and CLI smoke tests |
| Visual Identity | Bespoke Luxury Theme | `Starlight Indigo & Rose Quartz` animated SVG hero (`assets/hero-banner.svg`) + animated workflow visual(s) |
| Runtime Footprint | `0 runtime` | Deterministic, local-first execution with reproducible seeds |
| Security & IP Hygiene | Verified (`0` leaks) | Zero secrets, zero private URLs, zero external credentials — see [`SECURITY.md`](SECURITY.md) |

---

## 6. Security & Scope Boundary

This repository is strictly a **standalone, synthetic open-source reference kit** designed for reproducible engineering verification, architecture evaluation, and CI testing. It contains **no production credentials, no private endpoints, and no proprietary application internals**. See [`SECURITY.md`](SECURITY.md) for responsible disclosure guidelines and [`LICENSE`](LICENSE) for MIT licensing terms.
