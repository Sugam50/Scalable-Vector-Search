from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field


class SearchRequest(BaseModel):
    query: str = Field(..., description="Query text to search for")
    top_k: int = Field(10, description="Number of top results to return")


class SearchResultItem(BaseModel):
    id: str
    score: float
    metadata: Optional[Dict[str, Any]]


class SearchResponse(BaseModel):
    results: List[SearchResultItem]

