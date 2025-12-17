"""
RetrievedContext model for RAG Chatbot
Represents the relevant portions of book content retrieved in response to a user query
"""
from pydantic import BaseModel, Field
from typing import List, Optional
from uuid import UUID, uuid4
from datetime import datetime
from .book_content_chunk import BookContentChunk


class RetrievedContext(BaseModel):
    id: UUID = Field(default_factory=uuid4)
    query: str
    retrieved_chunks: List[BookContentChunk]
    retrieval_timestamp: datetime = Field(default_factory=datetime.utcnow)
    similarity_scores: List[float]  # Scores for each retrieved chunk
    
    class Config:
        json_encoders = {
            UUID: str,
            datetime: lambda v: v.isoformat()
        }