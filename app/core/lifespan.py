import asyncio
import logging
from contextlib import asynccontextmanager

import pinecone

from app.core.config import settings
from app.services.pinecone import PineconeService
from app.services.embeddings import EmbeddingService


@asynccontextmanager
async def lifespan(app):
    """
    Initialize Pinecone and embedding provider, attach services to app.state.
    """
    logging.info("Starting application lifespan - initializing services")

    # Initialize Pinecone
    pinecone_api_key = settings.PINECONE_API_KEY
    pinecone_env = settings.PINECONE_ENVIRONMENT
    pinecone.init(api_key=pinecone_api_key, environment=pinecone_env)

    # Create index if missing
    index_name = settings.PINECONE_INDEX
    if index_name not in pinecone.list_indexes():
        logging.info("Pinecone index not found; creating index", extra={"index": index_name})
        pinecone.create_index(name=index_name, dimension=settings.DIMENSION, metric=settings.PINECONE_METRIC)

    # Create service wrappers
    pinecone_service = PineconeService(index_name=index_name)
    embedding_service = EmbeddingService(provider=settings.EMBEDDING_PROVIDER)

    # attach to app state
    app.state.pinecone_service = pinecone_service
    app.state.embedding_service = embedding_service

    logging.info("Services initialized")
    try:
        yield
    finally:
        logging.info("Shutting down application lifespan")
        # no explicit shutdown for Pinecone client required; cleanup if needed
        # If embedding service has heavy resources, allow it to cleanup
        if hasattr(embedding_service, "close"):
            await asyncio.to_thread(getattr(embedding_service, "close"))

