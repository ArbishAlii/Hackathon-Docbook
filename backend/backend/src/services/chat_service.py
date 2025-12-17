"""
Chat service for RAG Chatbot
Manages chat sessions and conversation history
"""
from typing import List, Optional
from uuid import UUID
import uuid
from datetime import datetime
from ..models.chat_session import ChatSession
from ..models.message import Message
from ..models.source_reference import SourceReference
from ..db.database_manager import DatabaseManager
from ..utils.logging import log_info, log_error


class ChatService:
    def __init__(self):
        self.db_manager = DatabaseManager()
    
    async def create_session(self, session_token: str, metadata: Optional[dict] = None) -> ChatSession:
        """Create a new chat session"""
        try:
            log_info(f"Creating new session with token: {session_token}")
            
            session = ChatSession(
                session_token=session_token,
                metadata=metadata or {}
            )
            
            # Insert into database
            query = """
                INSERT INTO chat_sessions (id, session_token, metadata)
                VALUES ($1, $2, $3)
                RETURNING id, session_token, created_at, updated_at, metadata
            """
            record = await self.db_manager.connection.fetchrow(
                query,
                session.id,
                session.session_token,
                session.metadata
            )
            
            created_session = ChatSession(
                id=record['id'],
                session_token=record['session_token'],
                created_at=record['created_at'],
                updated_at=record['updated_at'],
                metadata=record['metadata']
            )
            
            log_info(f"Session created successfully with ID: {created_session.id}")
            return created_session
        except Exception as e:
            log_error("Error creating session", e)
            raise
    
    async def get_session(self, session_token: str) -> Optional[ChatSession]:
        """Retrieve a chat session by token"""
        try:
            log_info(f"Retrieving session with token: {session_token}")
            
            query = """
                SELECT id, session_token, created_at, updated_at, metadata
                FROM chat_sessions
                WHERE session_token = $1
            """
            record = await self.db_manager.connection.fetchrow(query, session_token)
            
            if record:
                # Get messages for the session
                messages = await self.get_session_messages(record['id'])
                
                session = ChatSession(
                    id=record['id'],
                    session_token=record['session_token'],
                    created_at=record['created_at'],
                    updated_at=record['updated_at'],
                    messages=messages,
                    metadata=record['metadata']
                )
                
                log_info(f"Retrieved session with ID: {session.id}")
                return session
            
            log_info(f"No session found with token: {session_token}")
            return None
        except Exception as e:
            log_error("Error retrieving session", e)
            raise
    
    async def get_session_messages(self, session_id: UUID) -> List[Message]:
        """Retrieve all messages for a session"""
        try:
            log_info(f"Retrieving messages for session: {session_id}")
            
            query = """
                SELECT id, session_id, role, content, timestamp, sources
                FROM messages
                WHERE session_id = $1
                ORDER BY timestamp ASC
            """
            records = await self.db_manager.connection.fetch(query, session_id)
            
            messages = []
            for record in records:
                # Parse sources from the database JSON
                sources = []
                if record['sources']:
                    for src in record['sources']:
                        source = SourceReference(
                            id=src.get('id', str(uuid.uuid4())),
                            message_id=record['id'],
                            chapter=src.get('chapter'),
                            section=src.get('section'),
                            url=src.get('url'),
                            text_snippet=src.get('text_snippet')
                        )
                        sources.append(source)
                
                message = Message(
                    id=record['id'],
                    session_id=record['session_id'],
                    role=record['role'],
                    content=record['content'],
                    timestamp=record['timestamp'],
                    sources=sources if sources else []
                )
                messages.append(message)
            
            log_info(f"Retrieved {len(messages)} messages for session: {session_id}")
            return messages
        except Exception as e:
            log_error("Error retrieving session messages", e)
            raise
    
    async def add_message(self, message: Message) -> Message:
        """Add a message to a session"""
        try:
            log_info(f"Adding message to session: {message.session_id}")
            
            # Prepare sources for database storage
            sources_data = []
            for src in message.sources:
                sources_data.append({
                    'id': str(src.id),
                    'message_id': str(src.message_id),
                    'chapter': src.chapter,
                    'section': src.section,
                    'url': src.url,
                    'text_snippet': src.text_snippet
                })
            
            query = """
                INSERT INTO messages (id, session_id, role, content, sources)
                VALUES ($1, $2, $3, $4, $5)
                RETURNING id, session_id, role, content, timestamp, sources
            """
            record = await self.db_manager.connection.fetchrow(
                query,
                message.id,
                message.session_id,
                message.role,
                message.content,
                sources_data
            )
            
            created_message = Message(
                id=record['id'],
                session_id=record['session_id'],
                role=record['role'],
                content=record['content'],
                timestamp=record['timestamp'],
                sources=message.sources  # Preserve the original source objects
            )
            
            log_info(f"Message added successfully with ID: {created_message.id}")
            return created_message
        except Exception as e:
            log_error("Error adding message", e)
            raise
    
    async def update_session(self, session_id: UUID, metadata: Optional[dict] = None) -> bool:
        """Update a session's metadata"""
        try:
            log_info(f"Updating session: {session_id}")
            
            # Update the updated_at timestamp and metadata
            query = """
                UPDATE chat_sessions
                SET updated_at = CURRENT_TIMESTAMP, metadata = $2
                WHERE id = $1
            """
            result = await self.db_manager.connection.execute(
                query,
                session_id,
                metadata or {}
            )
            
            # Check if the update was successful
            rows_affected = int(result.split()[-1]) if result.split() else 0
            
            if rows_affected > 0:
                log_info(f"Session {session_id} updated successfully")
                return True
            else:
                log_info(f"No session found with ID: {session_id}")
                return False
        except Exception as e:
            log_error("Error updating session", e)
            raise