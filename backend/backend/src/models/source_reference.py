"""
SourceReference model for RAG Chatbot
Represents the source of information in an assistant response
"""
from pydantic import BaseModel, Field
from typing import Optional
from uuid import UUID, uuid4


class SourceReference(BaseModel):
    id: UUID = Field(default_factory=uuid4)
    message_id: UUID
    chapter: Optional[str] = None
    section: Optional[str] = None
    url: Optional[str] = None
    text_snippet: Optional[str] = None