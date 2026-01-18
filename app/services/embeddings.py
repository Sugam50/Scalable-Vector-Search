from typing import List
import asyncio
import logging

from app.core.config import settings


class EmbeddingService:
    """
    Pluggable embedding provider. Uses OpenAI or sentence-transformers model.
    Blocking SDK calls run in a threadpool to keep the FastAPI event loop responsive.
    """

    def __init__(self, provider: str):
        self.provider = provider.lower()
        if self.provider == "openai":
            import openai

            if not settings.OPENAI_API_KEY:
                raise RuntimeError("OPENAI_API_KEY must be set for OpenAI provider")
            openai.api_key = settings.OPENAI_API_KEY
            self._client = openai
            self._model = settings.OPENAI_EMBEDDING_MODEL
        else:
            # sentence-transformers
            try:
                from sentence_transformers import SentenceTransformer
            except Exception as exc:
                logging.exception("sentence-transformers not available")
                raise
            self._model_name = settings.TRANSFORMER_MODEL
            # Load synchronously (may be large) but run during lifespan on startup
            self._model = SentenceTransformer(self._model_name)

    async def embed_texts(self, texts: List[str]) -> List[List[float]]:
        if self.provider == "openai":
            return await asyncio.to_thread(self._embed_openai, texts)
        else:
            return await asyncio.to_thread(self._embed_transformer, texts)

    def _embed_openai(self, texts: List[str]) -> List[List[float]]:
        # OpenAI supports batch inputs
        resp = self._client.Embedding.create(input=texts, model=self._model)
        embeddings = [d["embedding"] for d in resp["data"]]
        return embeddings

    def _embed_transformer(self, texts: List[str]) -> List[List[float]]:
        # SentenceTransformer returns numpy arrays; convert to lists
        embs = self._model.encode(texts, show_progress_bar=False)
        # If numpy array
        try:
            import numpy as np

            if isinstance(embs, np.ndarray):
                return embs.tolist()
        except Exception:
            pass
        return [list(e) for e in embs]

