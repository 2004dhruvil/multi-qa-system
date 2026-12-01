from pydantic import BaseModel
from datetime import datetime
from typing import List, Optional

class DocumentResponse(BaseModel):
    model_config = {"from_attributes": True, "populate_by_name": True}

    id: str
    user_id: str
    filename: str
    file_size: int
    page_count: int
    chunk_count: Optional[int] = 0
    status: str
    uploaded_at: datetime
    file_hash: Optional[str] = None

class DocumentListResponse(BaseModel):
    documents: List[DocumentResponse]
    total: int
