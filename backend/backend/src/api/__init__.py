"""
API routes module for RAG Chatbot
Sets up the FastAPI application and routing structure
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv
import os

load_dotenv()

# Import route handlers
from .chat_routes import router as chat_router
from .health_routes import router as health_router

def create_app():
    """Create and configure the FastAPI application"""
    app = FastAPI(
        title="RAG Chatbot API",
        description="API for the AI-Spec-Driven Book RAG Chatbot",
        version="1.0.0"
    )
    
    # Add CORS middleware
    app.add_middleware(
        CORSMiddleware,
        allow_origins=os.getenv("ALLOWED_ORIGINS", "*").split(","),
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    
    # Include API routes
    app.include_router(chat_router, prefix="/api", tags=["chat"])
    app.include_router(health_router, prefix="/api", tags=["health"])
    
    return app