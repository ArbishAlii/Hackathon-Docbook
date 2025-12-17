"""
Database module for RAG Chatbot
Handles database connections and schema management for Neon Postgres
"""
import os
import asyncpg
from typing import Optional
from dotenv import load_dotenv

load_dotenv()

class DatabaseManager:
    def __init__(self):
        self.connection: Optional[asyncpg.Connection] = None
        self.db_url = os.getenv("NEON_DB_URL", "")
        
    async def connect(self):
        """Establish connection to the Neon Postgres database"""
        try:
            self.connection = await asyncpg.connect(dsn=self.db_url)
            print("Successfully connected to Neon Postgres database")
        except Exception as e:
            print(f"Error connecting to database: {e}")
            raise
    
    async def disconnect(self):
        """Close the database connection"""
        if self.connection:
            await self.connection.close()
    
    async def create_tables(self):
        """Create all required tables based on the data model"""
        if not self.connection:
            raise Exception("Database not connected")
            
        # Create chat_sessions table
        await self.connection.execute("""
            CREATE TABLE IF NOT EXISTS chat_sessions (
                id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
                session_token TEXT UNIQUE NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                metadata JSONB
            )
        """)
        
        # Create messages table
        await self.connection.execute("""
            CREATE TABLE IF NOT EXISTS messages (
                id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
                session_id UUID REFERENCES chat_sessions(id) ON DELETE CASCADE,
                role TEXT NOT NULL CHECK (role IN ('user', 'assistant')),
                content TEXT NOT NULL,
                timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                sources JSONB  -- Stores array of source references
            )
        """)
        
        # Create source_references table
        await self.connection.execute("""
            CREATE TABLE IF NOT EXISTS source_references (
                id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
                message_id UUID REFERENCES messages(id) ON DELETE CASCADE,
                chapter TEXT,
                section TEXT,
                url TEXT,
                text_snippet TEXT
            )
        """)
        
        print("Database tables created successfully")