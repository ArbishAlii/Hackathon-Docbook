"""
Chat routes for RAG Chatbot API
"""
from fastapi import APIRouter, HTTPException, Depends
from typing import Optional, List
import uuid
from pydantic import BaseModel
from ..services.chat_service import ChatService
from ..services.rag_service import RAGService
from ..models.source_reference import SourceReference
from ..utils.logging import log_info, log_error
from ..utils.logging import handle_error


class ChatRequest(BaseModel):
    session_token: str
    message: str
    selected_text: Optional[str] = None
    include_citations: Optional[bool] = True


class SourceReferenceResponse(BaseModel):
    chapter: Optional[str]
    section: Optional[str]
    url: Optional[str]
    text_snippet: Optional[str]


class ChatResponse(BaseModel):
    response: str
    sources: List[SourceReferenceResponse]
    session_token: str


class ChatHistoryRequest(BaseModel):
    session_token: str


class MessageResponse(BaseModel):
    role: str
    content: str
    timestamp: str
    sources: List[SourceReferenceResponse]


class ChatHistoryResponse(BaseModel):
    messages: List[MessageResponse]


class HealthResponse(BaseModel):
    status: str
    timestamp: str


router = APIRouter()
chat_service = ChatService()
rag_service = RAGService()


@router.post("/chat", response_model=ChatResponse, 
             summary="Send a message to the chatbot",
             description="Send a message to the chatbot and receive a response grounded in book content")
@handle_error
async def chat_endpoint(request: ChatRequest):
    """
    Send a message to the chatbot and receive a response
    """
    log_info(f"Received chat request for session: {request.session_token}")
    
    # Get or create the chat session
    session = await chat_service.get_session(request.session_token)
    if not session:
        session = await chat_service.create_session(request.session_token)
    
    # Add user message to the session
    from ..models.message import Message
    user_message = Message(
        session_id=uuid.UUID(str(session.id)),
        role="user",
        content=request.message
    )
    await chat_service.add_message(user_message)
    
    # Get response from RAG service
    result = await rag_service.answer_question(
        question=request.message,
        session_id=str(session.id),
        selected_text=request.selected_text
    )
    
    # Create source references for the response
    source_refs = [
        SourceReferenceResponse(
            chapter=src.chapter,
            section=src.section,
            url=src.url,
            text_snippet=src.text_snippet
        )
        for src in result["sources"]
    ]
    
    # Add assistant message to the session
    assistant_message = Message(
        session_id=uuid.UUID(str(session.id)),
        role="assistant",
        content=result["response"],
        sources=result["sources"]
    )
    await chat_service.add_message(assistant_message)
    
    response = ChatResponse(
        response=result["response"],
        sources=source_refs,
        session_token=request.session_token
    )
    
    log_info(f"Returning chat response for session: {request.session_token}")
    return response


@router.get("/chat/history", response_model=ChatHistoryResponse,
            summary="Get chat history for a session",
            description="Retrieve the conversation history for a specific session")
@handle_error
async def get_chat_history(request: ChatHistoryRequest = None):
    """
    Get chat history for a session
    """
    # Note: FastAPI doesn't directly support query parameters with Pydantic models
    # We'll handle this differently
    pass


# Since FastAPI doesn't handle query parameters well with Pydantic, 
# I'll implement it with manual parameter extraction
from fastapi import Query


@router.get("/chat/history", response_model=ChatHistoryResponse,
            summary="Get chat history for a session",
            description="Retrieve the conversation history for a specific session")
@handle_error
async def get_chat_history_endpoint(
    session_token: str = Query(..., description="Unique identifier for the chat session")
):
    """
    Get chat history for a session
    """
    log_info(f"Retrieving chat history for session: {session_token}")
    
    # Get the session with messages
    session = await chat_service.get_session(session_token)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    
    # Convert messages to response format
    messages_response = []
    for msg in session.messages:
        source_refs = [
            SourceReferenceResponse(
                chapter=src.chapter,
                section=src.section,
                url=src.url,
                text_snippet=src.text_snippet
            )
            for src in msg.sources
        ]
        
        messages_response.append(
            MessageResponse(
                role=msg.role,
                content=msg.content,
                timestamp=msg.timestamp.isoformat(),
                sources=source_refs
            )
        )
    
    response = ChatHistoryResponse(messages=messages_response)
    log_info(f"Retrieved {len(messages_response)} messages for session: {session_token}")
    return response