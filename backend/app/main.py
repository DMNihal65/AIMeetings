"""Main FastAPI application for AI Meeting Intelligence Platform."""
import structlog
from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from starlette.exceptions import HTTPException as StarletteHTTPException

from app.config import settings
from app.database import connect_to_mongo, close_mongo_connection
from app.middleware.cors import add_cors_middleware
from app.middleware.logging import add_logging_middleware
# from app.middleware.rate_limiting import add_rate_limiting_middleware  # Disabled for now
from app.api import auth, upload, meetings, health

# Configure structured logging
structlog.configure(
    processors=[
        structlog.stdlib.filter_by_level,
        structlog.stdlib.add_logger_name,
        structlog.stdlib.add_log_level,
        structlog.stdlib.PositionalArgumentsFormatter(),
        structlog.processors.TimeStamper(fmt="iso"),
        structlog.processors.StackInfoRenderer(),
        structlog.processors.format_exc_info,
        structlog.processors.UnicodeDecoder(),
        structlog.processors.JSONRenderer()
    ],
    context_class=dict,
    logger_factory=structlog.stdlib.LoggerFactory(),
    wrapper_class=structlog.stdlib.BoundLogger,
    cache_logger_on_first_use=True,
)

logger = structlog.get_logger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Application lifespan manager for startup and shutdown events.
    
    Args:
        app: FastAPI application instance
    """
    # Startup
    logger.info("Starting AI Meeting Intelligence Platform")
    
    try:
        # Connect to MongoDB
        await connect_to_mongo()
        logger.info("Database connection established")
        
        # Create upload directory
        import os
        os.makedirs(settings.upload_dir, exist_ok=True)
        logger.info("Upload directory ensured", upload_dir=settings.upload_dir)
        
        logger.info("Application startup completed successfully")
        yield
        
    except Exception as e:
        logger.error("Application startup failed", error=str(e))
        raise
    
    # Shutdown
    logger.info("Shutting down AI Meeting Intelligence Platform")
    
    try:
        await close_mongo_connection()
        logger.info("Database connection closed")
        
    except Exception as e:
        logger.error("Error during shutdown", error=str(e))
    
    logger.info("Application shutdown completed")


def create_application() -> FastAPI:
    """
    Create and configure FastAPI application.
    
    Returns:
        FastAPI: Configured application instance
    """
    # Create FastAPI app
    app = FastAPI(
        title="AI Meeting Intelligence Platform",
        description="Analyze meeting recordings with AI to extract transcripts, summaries, action items, and key decisions",
        version="1.0.0",
        docs_url="/docs" if settings.debug else None,
        redoc_url="/redoc" if settings.debug else None,
        openapi_url="/openapi.json" if settings.debug else None,
        lifespan=lifespan
    )
    
    # Add middleware (order matters - last added is executed first)
    add_cors_middleware(app)
    # add_rate_limiting_middleware(app)  # Disabled for now
    add_logging_middleware(app)
    
    # Add exception handlers
    add_exception_handlers(app)
    
    # Include routers
    app.include_router(health.router, prefix="/api")
    app.include_router(auth.router, prefix="/api")
    app.include_router(upload.router, prefix="/api")
    app.include_router(meetings.router, prefix="/api")
    
    return app


def add_exception_handlers(app: FastAPI) -> None:
    """
    Add custom exception handlers to the application.
    
    Args:
        app: FastAPI application instance
    """
    
    @app.exception_handler(RequestValidationError)
    async def validation_exception_handler(request: Request, exc: RequestValidationError):
        """Handle request validation errors."""
        logger.warning(
            "Request validation failed",
            url=str(request.url),
            method=request.method,
            errors=exc.errors()
        )
        
        return JSONResponse(
            status_code=422,
            content={
                "detail": "Request validation failed",
                "errors": exc.errors(),
                "message": "Please check your request data and try again"
            }
        )
    
    @app.exception_handler(StarletteHTTPException)
    async def http_exception_handler(request: Request, exc: StarletteHTTPException):
        """Handle HTTP exceptions."""
        logger.warning(
            "HTTP exception occurred",
            url=str(request.url),
            method=request.method,
            status_code=exc.status_code,
            detail=exc.detail
        )
        
        return JSONResponse(
            status_code=exc.status_code,
            content={
                "detail": exc.detail,
                "status_code": exc.status_code
            }
        )
    
    @app.exception_handler(Exception)
    async def general_exception_handler(request: Request, exc: Exception):
        """Handle unexpected exceptions."""
        logger.error(
            "Unexpected exception occurred",
            url=str(request.url),
            method=request.method,
            error=str(exc),
            error_type=type(exc).__name__
        )
        
        return JSONResponse(
            status_code=500,
            content={
                "detail": "Internal server error",
                "message": "An unexpected error occurred. Please try again later."
            }
        )


# Create application instance
app = create_application()


@app.get("/", response_model=dict)
async def root():
    """Root endpoint with basic API information."""
    return {
        "message": "AI Meeting Intelligence Platform API",
        "version": "1.0.0",
        "status": "running",
        "docs": "/docs" if settings.debug else "disabled",
        "health": "/api/health"
    }


if __name__ == "__main__":
    import uvicorn
    
    logger.info("Starting server directly", 
               host=settings.host, 
               port=settings.port, 
               debug=settings.debug)
    
    uvicorn.run(
        "app.main:app",
        host=settings.host,
        port=settings.port,
        reload=settings.debug,
        log_level=settings.log_level.lower(),
        access_log=True
    )
