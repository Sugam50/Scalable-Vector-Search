from typing import List
import asyncio
import logging

from fastapi import APIRouter, HTTPException, Request
from starlette.status import HTTP_202_ACCEPTED

from app.schemas.ingest import BulkUpsertRequest, BulkUpsertResponse
from app.utils.batching import chunked
from app.core.config import settings

router = APIRouter()


@router.post("/bulk", response_model=BulkUpsertResponse, status_code=HTTP_202_ACCEPTED)
async def bulk_upsert(payload: BulkUpsertRequest, request: Request):
    """
    Accepts a list of {id, text, metadata}. Converts texts to embeddings and upserts to Pinecone in batches.
    """
    pinecone_service = request.app.state.pinecone_service
    embedding_service = request.app.state.embedding_service

    items = payload.items
    if not items:
        raise HTTPException(status_code=400, detail="No items provided")

    texts = [it.text for it in items]
    ids = [it.id for it in items]
    metadatas = [it.metadata for it in items]

    # produce embeddings (provider handles batching internally if needed)
    try:
        embeddings = await embedding_service.embed_texts(texts)
    except Exception as exc:
        logging.exception("Embedding generation failed")
        raise HTTPException(status_code=500, detail="Embedding generation failed") from exc

    # Prepare vectors as tuples (id, embedding, metadata)
    vectors = []
    for idx, emb in enumerate(embeddings):
        vectors.append((ids[idx], emb, metadatas[idx] or {}))

    batch_size = settings.BATCH_SIZE
    concurrency = settings.BATCH_CONCURRENCY

    semaphore = asyncio.Semaphore(concurrency)

    async def _upsert_batch(batch_vectors):
        async with semaphore:
            await pinecone_service.upsert(batch_vectors)

    tasks = []
    for chunk in chunked(vectors, batch_size):
        tasks.append(asyncio.create_task(_upsert_batch(chunk)))

    results = await asyncio.gather(*tasks, return_exceptions=True)

    errors = []
    for idx, r in enumerate(results):
        if isinstance(r, Exception):
            errors.append(str(r))

    return BulkUpsertResponse(
        upserted=len(vectors),
        batch_count=len(results),
        errors=errors,
    )

