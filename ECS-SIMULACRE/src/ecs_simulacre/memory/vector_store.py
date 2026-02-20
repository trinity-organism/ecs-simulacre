import hashlib
from typing import Iterable

from qdrant_client import QdrantClient
from qdrant_client.http import models


class QdrantMemory:
    def __init__(self, url: str, collection: str, embedding_size: int = 256) -> None:
        self._client = QdrantClient(url=url)
        self.collection = collection
        self.embedding_size = embedding_size
        self._ensure_collection()

    def _ensure_collection(self) -> None:
        collections = self._client.get_collections().collections
        names = {c.name for c in collections}
        if self.collection in names:
            return
        self._client.create_collection(
            collection_name=self.collection,
            vectors_config=models.VectorParams(size=self.embedding_size, distance=models.Distance.COSINE),
        )

    def ping(self) -> bool:
        _ = self._client.get_collections()
        return True

    def upsert_texts(self, goal: str, texts: Iterable[str]) -> None:
        points = []
        for text in texts:
            text = text.strip()
            if not text:
                continue
            points.append(
                models.PointStruct(
                    id=self._point_id(goal, text),
                    vector=self._embed(text),
                    payload={"goal": goal, "text": text},
                )
            )
        if points:
            self._client.upsert(collection_name=self.collection, points=points)

    @staticmethod
    def _point_id(goal: str, text: str) -> int:
        digest = hashlib.sha256(f"{goal}|{text}".encode("utf-8")).hexdigest()
        return int(digest[:16], 16)

    def _embed(self, text: str) -> list[float]:
        digest = hashlib.sha256(text.encode("utf-8")).digest()
        values = []
        while len(values) < self.embedding_size:
            for b in digest:
                values.append((b / 255.0) * 2 - 1)
                if len(values) >= self.embedding_size:
                    break
            digest = hashlib.sha256(digest).digest()
        return values
