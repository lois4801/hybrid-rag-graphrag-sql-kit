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
---

## Multi-Language Proof Suite

This repository is part of a **37-repository polyglot open-source engineering suite** spanning 7 production languages and infrastructure stacks. Explore the full [AI Engineering Proof Hub](https://github.com/lois4801/ai-engineering-proof-hub) or jump directly to native flagship repositories:

| Language / Stack | Flagship Repository | Focus Area |
| :--- | :--- | :--- |
| **Python** | [ai-systems-engineering-capstone-kit](https://github.com/lois4801/ai-systems-engineering-capstone-kit) | Unified 6-role AI, ML, Gen AI, Agentic, SWE & FDE primitives |
| **TypeScript** | [ts-agentic-streaming-sdk-kit](https://github.com/lois4801/ts-agentic-streaming-sdk-kit) | SSE/NDJSON streaming, incremental PII redaction & HITL tool sandbox |
| **Go** | [go-ai-gateway-rate-limiter](https://github.com/lois4801/go-ai-gateway-rate-limiter) | Race-free sharded rate limiter, failover router & idempotency middleware |
| **Java 21** | [java-enterprise-ai-workflow-engine](https://github.com/lois4801/java-enterprise-ai-workflow-engine) | Immutable DAG Saga orchestrator, tenant RBAC & SHA-256 audit ledger |
| **C# / .NET 8** | [dotnet-ai-adapter-kit](https://github.com/lois4801/dotnet-ai-adapter-kit) | Enterprise .NET AI provider adapter, circuit breaker & escalation hooks |
| **SQL / dbt** | [sql-dbt-data-quality-kit](https://github.com/lois4801/sql-dbt-data-quality-kit) | ELT runner, data quality gates & dbt staging/mart schema tests |
| **Terraform HCL** | [multicloud-ai-terraform-iac](https://github.com/lois4801/multicloud-ai-terraform-iac) | Multi-cloud AI infrastructure, budget guardrails & policy-as-code |
