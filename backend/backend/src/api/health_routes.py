"""
Health check routes for RAG Chatbot API
"""
from fastapi import APIRouter
from datetime import datetime
from typing import Dict, Any
import time

from ..config.settings import settings, validate_config
from ..vector_store.qdrant_manager import QdrantManager
from ..db.database_manager import DatabaseManager

router = APIRouter()


@router.get("/health", summary="Health check endpoint")
async def health_check():
    """Health check endpoint that verifies all services are operational"""
    start_time = time.time()

    # Check configuration
    config_status = True
    try:
        validate_config()
    except Exception:
        config_status = False

    # Check database connection
    db_status = True
    try:
        db_manager = DatabaseManager()
        await db_manager.connect()
        await db_manager.disconnect()
    except Exception:
        db_status = False

    # Check Qdrant connection
    qdrant_status = True
    try:
        qdrant_manager = QdrantManager()
        qdrant_manager.create_collection()  # This will test the connection
    except Exception:
        qdrant_status = False

    # Calculate response time
    response_time = round((time.time() - start_time) * 1000, 2)  # in milliseconds

    overall_status = "healthy" if all([config_status, db_status, qdrant_status]) else "degraded"

    health_info = {
        "status": overall_status,
        "timestamp": datetime.utcnow().isoformat(),
        "response_time_ms": response_time,
        "services": {
            "configuration": "ok" if config_status else "error",
            "database": "ok" if db_status else "error",
            "qdrant": "ok" if qdrant_status else "error",
        }
    }

    status_code = 200 if overall_status == "healthy" else 503
    return health_info