from __future__ import annotations

import re

from ecs_simulacre.cmf.models import ContextBlock


class ContextualRetrievalEnricher:
    """Chunk, enrich, and rerank context blocks for retrieval."""

    def split_semantic_chunks(self, text: str, max_chars: int = 1200) -> list[str]:
        paragraphs = [p.strip() for p in re.split(r"\n\s*\n", text) if p.strip()]
        if not paragraphs:
            return [text.strip()] if text.strip() else []

        chunks: list[str] = []
        current = ""
        for paragraph in paragraphs:
            candidate = f"{current}\n\n{paragraph}".strip() if current else paragraph
            if len(candidate) <= max_chars:
                current = candidate
                continue
            if current:
                chunks.append(current)
            current = paragraph
        if current:
            chunks.append(current)
        return chunks

    def enrich_chunk(self, chunk: str, *, source: str, summary: str = "") -> str:
        summary = summary.strip() or "No summary provided."
        header = f"[context source={source}] {summary}"
        return f"{header}\n\n{chunk.strip()}".strip()

    def prepare_blocks(
        self,
        blocks: list[ContextBlock],
        *,
        max_chunks_per_block: int = 3,
        chunk_size_chars: int = 1200,
    ) -> list[ContextBlock]:
        prepared: list[ContextBlock] = []
        for block in blocks:
            chunks = self.split_semantic_chunks(block.content, max_chars=chunk_size_chars)
            if not chunks:
                continue
            summary = " ".join(chunks[0].split()[:18])
            for i, chunk in enumerate(chunks[: max(1, max_chunks_per_block)], start=1):
                prepared.append(
                    ContextBlock(
                        block_id=f"{block.block_id}_c{i}",
                        source=block.source,
                        content=self.enrich_chunk(chunk, source=block.source, summary=summary),
                        metadata={**block.metadata, "chunk_index": i},
                    )
                )
        return prepared

    def rerank(self, query: str, blocks: list[ContextBlock], top_k: int = 6) -> list[ContextBlock]:
        q_terms = {t for t in re.findall(r"[A-Za-z0-9_]+", query.lower()) if len(t) > 2}
        scored: list[ContextBlock] = []
        for block in blocks:
            b_terms = {t for t in re.findall(r"[A-Za-z0-9_]+", block.content.lower()) if len(t) > 2}
            overlap = len(q_terms & b_terms)
            denom = max(1, len(q_terms))
            rank = overlap / denom
            scored.append(
                ContextBlock(
                    block_id=block.block_id,
                    source=block.source,
                    content=block.content,
                    rank=rank,
                    metadata=dict(block.metadata),
                )
            )
        return sorted(scored, key=lambda b: b.rank, reverse=True)[: max(1, top_k)]

