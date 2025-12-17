"""
Error handling and logging utilities for RAG Chatbot
"""
import logging
from typing import Optional
from fastapi import HTTPException, status
from fastapi.responses import JSONResponse
import traceback
import sys


def setup_logging():
    """Setup logging configuration"""
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler("rag_chatbot.log"),
            logging.StreamHandler(sys.stdout)
        ]
    )
    
    return logging.getLogger("rag_chatbot")


# Global logger instance
logger = setup_logging()


def log_info(message: str):
    """Log an info message"""
    logger.info(message)


def log_warning(message: str):
    """Log a warning message"""
    logger.warning(message)


def log_error(message: str, exc: Optional[Exception] = None):
    """Log an error message with optional exception details"""
    if exc:
        logger.error(f"{message} - Error: {str(exc)} - Traceback: {traceback.format_exc()}")
    else:
        logger.error(message)


def log_debug(message: str):
    """Log a debug message"""
    logger.debug(message)


class ChatbotError(HTTPException):
    """Custom exception for chatbot-specific errors"""
    
    def __init__(self, detail: str, status_code: int = status.HTTP_500_INTERNAL_SERVER_ERROR):
        super().__init__(status_code=status_code, detail=detail)


class ContentNotFoundError(ChatbotError):
    """Raised when content is not found in the book"""
    
    def __init__(self, detail: str = "Content not found in the book"):
        super().__init__(detail=detail, status_code=status.HTTP_404_NOT_FOUND)


class ValidationError(ChatbotError):
    """Raised when validation fails"""
    
    def __init__(self, detail: str):
        super().__init__(detail=detail, status_code=status.HTTP_422_UNPROCESSABLE_ENTITY)


def handle_error(func):
    """Decorator to handle errors in API endpoints"""
    async def wrapper(*args, **kwargs):
        try:
            return await func(*args, **kwargs)
        except ChatbotError:
            # Re-raise chatbot-specific errors
            raise
        except Exception as e:
            log_error(f"Unexpected error in {func.__name__}", e)
            raise ChatbotError(detail="An unexpected error occurred")
    
    return wrapper