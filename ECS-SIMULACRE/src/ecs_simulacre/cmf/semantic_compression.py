from __future__ import annotations

import re

from ecs_simulacre.cmf.models import ContextBlock


class SemanticCompressor:
    """Lightweight semantic compressor with non-linear decay strategy."""

    def compress(self, text: str, ratio: float) -> str:
        ratio = min(max(ratio, 0.0), 0.95)
        if ratio <= 0.0:
            return text

        sentences = [s.strip() for s in re.split(r"(?<=[.!?])\s+", text.strip()) if s.strip()]
        if len(sentences) <= 2:
            words = text.split()
            keep = max(1, int(len(words) * (1.0 - ratio)))
            return " ".join(words[:keep]).strip()

        keep_count = max(2, int(len(sentences) * (1.0 - ratio)))
        if keep_count >= len(sentences):
            return text

        # Preserve edges (primacy/recency) and sample middle.
        kept = [sentences[0], sentences[-1]]
        remaining = keep_count - 2
        if remaining > 0:
            middle = sentences[1:-1]
            stride = max(1, len(middle) // remaining)
            kept.extend(middle[::stride][:remaining])
        return " ".join(kept).strip()

    def compress_block(self, block: ContextBlock, ratio: float) -> ContextBlock:
        return ContextBlock(
            block_id=block.block_id,
            source=block.source,
            content=self.compress(block.content, ratio),
            rank=block.rank,
            metadata={**block.metadata, "compression_ratio": ratio},
        )

    def apply_non_linear_decay(
        self,
        *,
        recent: list[ContextBlock],
        episodic: list[ContextBlock],
        historical: list[ContextBlock],
        recent_ratio: float = 0.05,
        episodic_ratio: float = 0.5,
        historical_ratio: float = 0.85,
    ) -> list[ContextBlock]:
        out: list[ContextBlock] = []
        out.extend(self.compress_block(block, recent_ratio) for block in recent)
        out.extend(self.compress_block(block, episodic_ratio) for block in episodic)
        out.extend(self.compress_block(block, historical_ratio) for block in historical)
        return out

