from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field


class UpsertItem(BaseModel):
    id: str = Field(..., description="Unique identifier for the vector")
    text: str = Field(..., description="Text to convert to embedding")
    metadata: Optional[Dict[str, Any]] = Field(default_factory=dict)


class BulkUpsertRequest(BaseModel):
    items: List[UpsertItem]


class BulkUpsertResponse(BaseModel):
    upserted: int
    batch_count: int
    errors: List[str] = Field(default_factory=list)

