"""CORS middleware configuration."""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import structlog

from app.config import settings

logger = structlog.get_logger(__name__)


def add_cors_middleware(app: FastAPI) -> None:
    """
    Add CORS middleware to FastAPI application.
    
    Args:
        app: FastAPI application instance
    """
    logger.info("Adding CORS middleware", 
               allowed_origins=settings.allowed_origins_list)
    
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.allowed_origins_list,
        allow_credentials=True,
        allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
        allow_headers=[
            "Authorization",
            "Content-Type",
            "Accept",
            "Origin",
            "User-Agent",
            "DNT",
            "Cache-Control",
            "X-Requested-With",
        ],
        expose_headers=["*"],
        max_age=3600,  # 1 hour
    )
