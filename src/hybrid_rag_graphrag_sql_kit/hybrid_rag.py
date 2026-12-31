"""Zero-dependency Hybrid RAG combining Okapi BM25, TF-IDF Cosine, and Reciprocal Rank Fusion."""

from __future__ import annotations

import math
import re
import unicodedata
from collections import Counter

from .schemas import DocumentChunk, RetrievalHit

_STOP_WORDS = frozenset({
    "a", "an", "and", "are", "as", "at", "be", "by", "for", "from", "in", "is",
    "it", "of", "on", "or", "that", "the", "to", "was", "were", "with",
    "le", "la", "les", "un", "une", "des", "de", "du", "et", "en", "est", "pour", "sur", "avec",
})


def tokenize(text: str) -> list[str]:
    """Accent-insensitive tokenizer preserving numeric route/code tokens across EN/FR."""
    normalized = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode("ascii").lower()
    raw_tokens = re.findall(r"[a-z0-9]+(?:[.-][a-z0-9]+)?", normalized)
    return [tok for tok in raw_tokens if tok not in _STOP_WORDS and (len(tok) > 1 or tok.isdigit())]


class BM25Index:
    """Okapi BM25 lexical index."""

    def __init__(self, k1: float = 1.5, b: float = 0.75) -> None:
        self.k1 = k1
        self.b = b
        self._docs: list[DocumentChunk] = []
        self._term_freqs: list[Counter[str]] = []
        self._doc_freqs: Counter[str] = Counter()
        self._doc_lens: list[int] = []
        self._avg_len: float = 0.0

    def add_documents(self, chunks: list[DocumentChunk]) -> None:
        for chunk in chunks:
            tokens = tokenize(chunk.text)
            tf = Counter(tokens)
            self._docs.append(chunk)
            self._term_freqs.append(tf)
            self._doc_lens.append(len(tokens))
            for term in tf:
                self._doc_freqs[term] += 1
        total_len = sum(self._doc_lens)
        self._avg_len = (total_len / len(self._docs)) if self._docs else 0.0

    def score_all(self, query: str) -> dict[str, float]:
        q_tokens = tokenize(query)
        n_docs = len(self._docs)
        if n_docs == 0 or not q_tokens:
            return {}
        scores: dict[str, float] = {}
        for idx, doc in enumerate(self._docs):
            tf_map = self._term_freqs[idx]
            dl = self._doc_lens[idx]
            score = 0.0
            for term in q_tokens:
                tf = tf_map.get(term, 0)
                if tf == 0:
                    continue
                df = self._doc_freqs.get(term, 0)
                idf = math.log(1.0 + (n_docs - df + 0.5) / (df + 0.5))
                denom = tf + self.k1 * (1.0 - self.b + self.b * (dl / max(self._avg_len, 1e-9)))
                score += idf * (tf * (self.k1 + 1.0)) / max(denom, 1e-9)
            scores[doc.doc_id] = score
        return scores


class TfIdfCosineIndex:
    """L2-normalized TF-IDF vector index for dense-like semantic cosine scoring."""

    def __init__(self) -> None:
        self._docs: list[DocumentChunk] = []
        self._term_freqs: list[Counter[str]] = []
        self._doc_freqs: Counter[str] = Counter()

    def add_documents(self, chunks: list[DocumentChunk]) -> None:
        for chunk in chunks:
            tf = Counter(tokenize(chunk.text))
            self._docs.append(chunk)
            self._term_freqs.append(tf)
            for term in tf:
                self._doc_freqs[term] += 1

    def _idf(self, term: str) -> float:
        n_docs = len(self._docs)
        df = self._doc_freqs.get(term, 0)
        return math.log((1.0 + n_docs) / (1.0 + df)) + 1.0

    def _vector(self, tf: Counter[str]) -> dict[str, float]:
        vec = {t: (1.0 + math.log(c)) * self._idf(t) for t, c in tf.items() if c > 0}
        norm = math.sqrt(sum(v * v for v in vec.values()))
        if norm == 0.0:
            return {}
        return {t: v / norm for t, v in vec.items()}

    def score_all(self, query: str) -> dict[str, float]:
        q_vec = self._vector(Counter(tokenize(query)))
        if not q_vec or not self._docs:
            return {}
        scores: dict[str, float] = {}
        for idx, doc in enumerate(self._docs):
            d_vec = self._vector(self._term_freqs[idx])
            dot = sum(val * d_vec.get(term, 0.0) for term, val in q_vec.items())
            scores[doc.doc_id] = max(0.0, min(1.0, dot))
        return scores


class HybridRetriever:
    """Combines BM25 lexical scores and TF-IDF cosine similarity via Reciprocal Rank Fusion (RRF)."""

    def __init__(self, rrf_k: int = 60) -> None:
        if rrf_k < 1:
            raise ValueError("rrf_k must be >= 1")
        self.rrf_k = rrf_k
        self._bm25 = BM25Index()
        self._tfidf = TfIdfCosineIndex()
        self._by_id: dict[str, DocumentChunk] = {}

    def index(self, chunks: list[DocumentChunk]) -> None:
        for c in chunks:
            self._by_id[c.doc_id] = c
        self._bm25.add_documents(chunks)
        self._tfidf.add_documents(chunks)

    def search(self, query: str, top_k: int = 5, min_score: float = 0.0) -> list[RetrievalHit]:
        if top_k < 1:
            raise ValueError("top_k must be >= 1")
        bm25_scores = self._bm25.score_all(query)
        cos_scores = self._tfidf.score_all(query)
        if not bm25_scores and not cos_scores:
            return []

        bm25_ranked = [
            doc_id for doc_id, s in sorted(bm25_scores.items(), key=lambda kv: (-kv[1], kv[0])) if s > 0.0
        ]
        cos_ranked = [
            doc_id for doc_id, s in sorted(cos_scores.items(), key=lambda kv: (-kv[1], kv[0])) if s > 0.0
        ]

        rrf_totals: dict[str, float] = {}
        for rank, doc_id in enumerate(bm25_ranked, start=1):
            rrf_totals[doc_id] = rrf_totals.get(doc_id, 0.0) + 1.0 / (self.rrf_k + rank)
        for rank, doc_id in enumerate(cos_ranked, start=1):
            rrf_totals[doc_id] = rrf_totals.get(doc_id, 0.0) + 1.0 / (self.rrf_k + rank)

        ordered = sorted(rrf_totals.items(), key=lambda kv: (-kv[1], kv[0]))
        hits: list[RetrievalHit] = []
        for idx, (doc_id, rrf) in enumerate(ordered, start=1):
            if rrf < min_score:
                continue
            doc = self._by_id[doc_id]
            hits.append(
                RetrievalHit(
                    doc_id=doc_id,
                    text=doc.text,
                    bm25_score=round(bm25_scores.get(doc_id, 0.0), 6),
                    cosine_score=round(cos_scores.get(doc_id, 0.0), 6),
                    rrf_score=round(rrf, 6),
                    rank=idx,
                    metadata=dict(doc.metadata),
                )
            )
            if len(hits) >= top_k:
                break
        return hits
