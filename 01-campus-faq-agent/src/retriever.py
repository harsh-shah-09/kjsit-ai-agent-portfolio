import math
import re
from collections import Counter
from dataclasses import dataclass
from pathlib import Path


@dataclass
class DocumentChunk:
    source: str
    section: str
    content: str


@dataclass
class RetrievalResult:
    chunk: DocumentChunk
    score: float

STOPWORDS = {
    "a", "an", "and", "are", "as", "at", "be", "by", "can", "do", "does",
    "for", "from", "how", "i", "if", "in", "is", "it", "my", "of", "on",
    "or", "the", "to", "what", "when", "where", "which", "who", "will", "with",
}


def _tokenize(text: str) -> list[str]:
    return [
        tok for tok in re.findall(r"[a-z0-9]+", text.lower())
        if tok not in STOPWORDS
    ]


class DepartmentRetriever:
    """Lightweight TF-IDF retriever with a strict minimum similarity gate."""

    def __init__(self, docs_dir: str | Path):
        self.docs_dir = Path(docs_dir)
        self.chunks: list[DocumentChunk] = []
        self._doc_freqs: Counter[str] = Counter()
        self._chunk_tfs: list[Counter[str]] = []
        self._load_and_index()

    def _load_and_index(self) -> None:
        if not self.docs_dir.exists():
            raise FileNotFoundError(f"Docs directory not found: {self.docs_dir}")

        for md_file in sorted(self.docs_dir.glob("*.md")):
            text = md_file.read_text(encoding="utf-8")
            sections = re.split(r"\n(?=## )", text.strip())
            for raw_section in sections:
                lines = raw_section.strip().splitlines()
                if not lines:
                    continue
                heading = lines[0].lstrip("# ").strip()
                body = "\n".join(lines).strip()
                self.chunks.append(
                    DocumentChunk(
                        source=md_file.name,
                        section=heading,
                        content=body,
                    )
                )

        for chunk in self.chunks:
            tokens = _tokenize(chunk.content)
            tf = Counter(tokens)
            self._chunk_tfs.append(tf)
            for token in set(tokens):
                self._doc_freqs[token] += 1

    def _tfidf_vector(self, tf: Counter[str]) -> dict[str, float]:
        num_docs = max(len(self.chunks), 1)
        return {
            term: count * (math.log((num_docs + 1) / (self._doc_freqs[term] + 1)) + 1.0)
            for term, count in tf.items()
        }

    @staticmethod
    def _cosine_similarity(vec_a: dict[str, float], vec_b: dict[str, float]) -> float:
        common = set(vec_a.keys()) & set(vec_b.keys())
        if not common:
            return 0.0
        dot = sum(vec_a[k] * vec_b[k] for k in common)
        norm_a = math.sqrt(sum(v * v for v in vec_a.values()))
        norm_b = math.sqrt(sum(v * v for v in vec_b.values()))
        if norm_a == 0.0 or norm_b == 0.0:
            return 0.0
        return dot / (norm_a * norm_b)

    def retrieve(
        self, query: str, top_k: int = 3, min_score: float = 0.08
    ) -> list[RetrievalResult]:
        query_tf = Counter(_tokenize(query))
        query_vec = self._tfidf_vector(query_tf)

        scored: list[RetrievalResult] = []
        for chunk, chunk_tf in zip(self.chunks, self._chunk_tfs, strict=True):
            chunk_vec = self._tfidf_vector(chunk_tf)
            score = self._cosine_similarity(query_vec, chunk_vec)
            if score >= min_score:
                scored.append(RetrievalResult(chunk=chunk, score=round(score, 4)))

        scored.sort(key=lambda r: r.score, reverse=True)
        return scored[:top_k]