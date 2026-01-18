from typing import List

from fastapi import APIRouter, HTTPException, Request
from app.schemas.search import SearchRequest, SearchResponse, SearchResultItem

router = APIRouter()


@router.post("/", response_model=SearchResponse)
async def search(req: SearchRequest, request: Request):
    """
    Query -> embedding -> Pinecone query -> return results
    """
    embedding_service = request.app.state.embedding_service
    pinecone_service = request.app.state.pinecone_service

    try:
        query_embedding = (await embedding_service.embed_texts([req.query]))[0]
    except Exception as exc:
        raise HTTPException(status_code=500, detail="Embedding generation failed") from exc

    try:
        query_result = await pinecone_service.query(query_embedding, top_k=req.top_k)
    except Exception as exc:
        raise HTTPException(status_code=500, detail="Vector DB query failed") from exc

    items: List[SearchResultItem] = []
    for match in query_result.get("matches", []):
        items.append(
            SearchResultItem(
                id=match.get("id"),
                score=match.get("score"),
                metadata=match.get("metadata"),
            )
        )

    return SearchResponse(results=items)

