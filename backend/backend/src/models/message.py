"""
Message model for RAG Chatbot
Represents a single message in the conversation
"""
from pydantic import BaseModel, Field
from typing import List, Optional, TYPE_CHECKING
from uuid import UUID, uuid4
from datetime import datetime

if TYPE_CHECKING:
    from .source_reference import SourceReference


class Message(BaseModel):
    id: UUID = Field(default_factory=uuid4)
    session_id: UUID
    role: str  # either "user" or "assistant"
    content: str
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    sources: Optional[List['SourceReference']] = []

    class Config:
        json_encoders = {
            UUID: str,
            datetime: lambda v: v.isoformat()
        }