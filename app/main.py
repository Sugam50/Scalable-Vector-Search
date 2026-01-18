from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware

from app.core.logging import configure_structured_logging
from app.core.lifespan import lifespan
from app.api.ingest import router as ingest_router
from app.api.search import router as search_router

configure_structured_logging()

app = FastAPI(title="Scalable Vector Search", lifespan=lifespan)

# Basic CORS (allow all for flexibility; tighten in production via env)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(ingest_router, prefix="/ingest", tags=["ingest"])
app.include_router(search_router, prefix="/search", tags=["search"])


@app.get("/health")
async def health():
    return {"status": "ok"}


@app.get("/ready")
async def ready(request: Request):
    """
    Readiness checks whether Pinecone index and embedding provider are initialized.
    """
    app_state = request.app.state
    ready = getattr(app_state, "pinecone_service", None) is not None and getattr(
        app_state, "embedding_service", None
    ) is not None
    return {"ready": ready}


@app.exception_handler(Exception)
async def generic_exception_handler(request: Request, exc: Exception):
    # Centralized error handling with structured logging
    import logging

    logging.exception("Unhandled exception")
    return JSONResponse(status_code=500, content={"detail": "Internal Server Error"})

