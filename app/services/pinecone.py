import asyncio
from typing import List, Tuple
import logging

import pinecone


class PineconeService:
    """
    Thin async wrapper around Pinecone Index operations. Uses threadpool for blocking calls.
    """

    def __init__(self, index_name: str):
        self.index_name = index_name
        # pinecone.Index is a thin client bound to an index name
        self._index = pinecone.Index(index_name)

    async def upsert(self, vectors: List[Tuple[str, List[float], dict]]):
        """
        Upsert accepts a list of (id, vector, metadata)
        """
        def _do_upsert(vs: List[Tuple[str, List[float], dict]]):
            # Pinecone expects list of (id, vector, metadata)
            try:
                self._index.upsert(vectors=[(str(i), v, m) for i, v, m in vs])
            except Exception:
                logging.exception("Pinecone upsert failed")
                raise

        await asyncio.to_thread(_do_upsert, vectors)

    async def query(self, vector: List[float], top_k: int = 10) -> dict:
        def _do_query(v, k):
            try:
                return self._index.query(vector=v, top_k=k, include_metadata=True, include_values=False)
            except Exception:
                logging.exception("Pinecone query failed")
                raise

        return await asyncio.to_thread(_do_query, vector, top_k)

