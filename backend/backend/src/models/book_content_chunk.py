"""
BookContentChunk model for RAG Chatbot
Represents a semantically indexed segment of the book content stored in the vector database
"""
from pydantic import BaseModel, Field
from typing import Optional, List
from uuid import UUID, uuid4


class BookContentChunk(BaseModel):
    id: UUID = Field(default_factory=uuid4)
    chapter: Optional[str] = None
    section: Optional[str] = None
    text_content: str
    source_url: Optional[str] = None
    embedding_vector: List[float]  # The vector representation of the content
    metadata: Optional[dict] = {}