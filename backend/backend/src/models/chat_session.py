"""
ChatSession model for RAG Chatbot
Represents a conversation with the chatbot, including history of questions and responses
"""
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from uuid import UUID, uuid4
from datetime import datetime


class ChatSession(BaseModel):
    id: UUID = Field(default_factory=uuid4)
    session_token: str
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    messages: List['Message'] = []
    metadata: Optional[Dict[str, Any]] = {}
    
    class Config:
        json_encoders = {
            UUID: str,
            datetime: lambda v: v.isoformat()
        }