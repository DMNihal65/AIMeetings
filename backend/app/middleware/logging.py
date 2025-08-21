"""Request logging middleware."""
import time
import uuid
from typing import Callable
from fastapi import FastAPI, Request, Response
from fastapi.routing import APIRoute
import structlog

logger = structlog.get_logger(__name__)


class LoggingRoute(APIRoute):
    """Custom route class that logs requests and responses."""
    
    def get_route_handler(self) -> Callable:
        original_route_handler = super().get_route_handler()
        
        async def custom_route_handler(request: Request) -> Response:
            # Generate request ID
            request_id = str(uuid.uuid4())
            
            # Start timing
            start_time = time.time()
            
            # Log request
            logger.info(
                "Request started",
                request_id=request_id,
                method=request.method,
                url=str(request.url),
                client_ip=request.client.host if request.client else None,
                user_agent=request.headers.get("user-agent"),
                content_length=request.headers.get("content-length")
            )
            
            try:
                # Process request
                response = await original_route_handler(request)
                
                # Calculate duration
                duration = time.time() - start_time
                
                # Log response
                logger.info(
                    "Request completed",
                    request_id=request_id,
                    method=request.method,
                    url=str(request.url),
                    status_code=response.status_code,
                    duration_ms=round(duration * 1000, 2)
                )
                
                return response
                
            except Exception as e:
                # Calculate duration
                duration = time.time() - start_time
                
                # Log error
                logger.error(
                    "Request failed",
                    request_id=request_id,
                    method=request.method,
                    url=str(request.url),
                    duration_ms=round(duration * 1000, 2),
                    error=str(e),
                    error_type=type(e).__name__
                )
                
                raise
        
        return custom_route_handler


def add_logging_middleware(app: FastAPI) -> None:
    """
    Add request logging to FastAPI application.
    
    Args:
        app: FastAPI application instance
    """
    logger.info("Adding request logging middleware")
    
    # Replace default route class with logging route
    app.router.route_class = LoggingRoute
