from __future__ import annotations

import re
from typing import Iterable

from ecs_simulacre.cmf.models import ContextBlock, TokenReport


class IngestionTokenizer:
    """Ingest raw documents and count tokens with graceful fallback."""

    def __init__(self, default_encoding: str = "o200k_base") -> None:
        self.default_encoding = default_encoding

    def count_tokens(self, text: str, encoding_name: str | None = None) -> TokenReport:
        encoding_name = encoding_name or self.default_encoding
        try:
            import tiktoken  # type: ignore

            enc = tiktoken.get_encoding(encoding_name)
            return TokenReport(tokens=len(enc.encode(text)), encoding=encoding_name, estimated=False)
        except Exception:
            # Rough fallback: split by non-space sequences.
            approx = len(re.findall(r"\S+", text))
            return TokenReport(tokens=max(1, approx), encoding=f"{encoding_name}-fallback", estimated=True)

    def ingest_documents(self, documents: Iterable[str | dict[str, str]]) -> list[ContextBlock]:
        blocks: list[ContextBlock] = []
        for idx, doc in enumerate(documents, start=1):
            if isinstance(doc, dict):
                source = doc.get("source", f"doc_{idx:03d}")
                content = doc.get("content", "")
            else:
                source = f"doc_{idx:03d}"
                content = str(doc)
            blocks.append(
                ContextBlock(
                    block_id=f"blk_{idx:03d}",
                    source=source,
                    content=content.strip(),
                    metadata={"ingested_index": idx},
                )
            )
        return blocks

