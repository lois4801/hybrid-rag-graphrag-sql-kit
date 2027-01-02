-- Retrieval & Agent Telemetry Queries (hybrid-rag-graphrag-sql-kit)
SELECT chunk_id, rrf_score, tokens_used
FROM rag_retrieval_traces
WHERE step_allowed = 1
ORDER BY rrf_score DESC;

SELECT SUM(tokens_used) AS total_tokens, ROUND(SUM(cost_usd), 6) AS total_cost_usd
FROM rag_retrieval_traces;

SELECT step_allowed, COUNT(*) AS step_count
FROM rag_retrieval_traces
GROUP BY step_allowed;
