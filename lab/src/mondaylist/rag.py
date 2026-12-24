"""Find the right passages of the textbook, so an answer can cite them."""

from __future__ import annotations

import re
import zlib
from dataclasses import dataclass

import faiss
import numpy as np
from rank_bm25 import BM25Okapi


@dataclass(frozen=True)
class Chunk:
    id: str
    heading: str
    text: str


def words(text: str) -> list[str]:
    return re.findall(r"[a-z0-9.]*[a-z0-9]", text.lower())


def chunk_markdown(source: str, size: int = 120) -> list[Chunk]:
    """Split at headings, then at paragraph ends once a chunk is big enough."""
    chunks: list[Chunk] = []
    for section in re.split(r"(?m)^(?=#{1,4} )", source):
        heading, _, body = section.partition("\n")
        part: list[str] = []
        for paragraph in [*re.split(r"\n\s*\n", body.strip()), None]:
            if part and (paragraph is None or len(words(" ".join(part))) >= size):
                title = heading.lstrip("# ").strip()
                chunks.append(Chunk(f"c{len(chunks):03d}", title, "\n\n".join(part)))
                part = []
            if paragraph:
                part.append(paragraph)
    return chunks


def embed(texts: list[str], dims: int = 512) -> np.ndarray:
    """A stand-in embedding: hashed letter groups, scaled to length 1.

    It runs offline and catches spelling variants. It does not understand
    meaning. Replace it with a real embedding model for real use.
    """
    out = np.zeros((len(texts), dims), dtype="float32")
    for i, text in enumerate(texts):
        for word in words(text):
            padded = f"<{word}>"
            for k in range(len(padded) - 2):
                out[i, zlib.crc32(padded[k : k + 3].encode()) % dims] += 1
    out = np.sqrt(out)
    return out / np.maximum(np.linalg.norm(out, axis=1, keepdims=True), 1e-9)


class Library:
    """Keyword search and vector search, merged by rank."""

    def __init__(self, chunks: list[Chunk]) -> None:
        self.chunks = chunks
        texts = [f"{c.heading} {c.text}" for c in chunks]
        self.vectors = embed(texts)
        self.index = faiss.IndexFlatIP(self.vectors.shape[1])
        self.index.add(self.vectors)
        self.bm25 = BM25Okapi([words(t) for t in texts])

    def search(self, question: str, k: int = 4, pool: int = 20) -> list[Chunk]:
        pool = min(pool, len(self.chunks))
        by_vector = self.index.search(embed([question]), pool)[1][0]
        by_word = np.argsort(-self.bm25.get_scores(words(question)))[:pool]
        fused: dict[int, float] = {}
        for ranking in (by_vector, by_word):
            for place, i in enumerate(ranking):
                fused[int(i)] = fused.get(int(i), 0) + 1 / (60 + place)
        best = sorted(fused, key=lambda i: -fused[i])
        return [self.chunks[i] for i in self._varied(best, fused, k)]

    def _varied(self, best: list[int], score: dict[int, float], k: int) -> list[int]:
        """MMR: prefer relevant chunks that do not repeat what we already have."""
        top = max(score.values())
        chosen: list[int] = []
        while best and len(chosen) < k:

            def value(i: int) -> float:
                repeat = max(
                    (float(self.vectors[i] @ self.vectors[j]) for j in chosen), default=0
                )
                return 0.8 * score[i] / top - 0.2 * repeat

            pick = max(best, key=value)
            chosen.append(pick)
            best.remove(pick)
        return chosen


def recall_at_k(library: Library, golden: list[tuple[str, str]], k: int = 4) -> float:
    """Share of test questions whose right section is among the top k."""
    hits = [any(want in c.heading for c in library.search(q, k)) for q, want in golden]
    return sum(hits) / len(hits)
