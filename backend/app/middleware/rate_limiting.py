"""Rate limiting middleware for API protection."""
import time
from typing import Dict, Optional
from fastapi import FastAPI, Request, HTTPException, status
from collections import defaultdict, deque
import structlog

logger = structlog.get_logger(__name__)


class RateLimiter:
    """Simple in-memory rate limiter using sliding window."""
    
    def __init__(self):
        # Store request timestamps for each client
        self.clients: Dict[str, deque] = defaultdict(lambda: deque())
        
        # Rate limiting rules: {path_pattern: (requests, window_seconds)}
        self.rules = {
            "/api/auth/signup": (5, 300),    # 5 signups per 5 minutes
            "/api/auth/login": (10, 300),    # 10 login attempts per 5 minutes
            "/api/upload": (10, 3600),       # 10 uploads per hour
            "default": (100, 3600)           # 100 requests per hour for other endpoints
        }
    
    def _get_client_id(self, request: Request) -> str:
        """Get client identifier for rate limiting."""
        # Use IP address as client identifier
        # In production, you might want to use user ID for authenticated requests
        return request.client.host if request.client else "unknown"
    
    def _get_rate_limit_rule(self, path: str) -> tuple:
        """Get rate limit rule for a given path."""
        for pattern, rule in self.rules.items():
            if pattern in path and pattern != "default":
                return rule
        return self.rules["default"]
    
    def _clean_old_requests(self, client_requests: deque, window_seconds: int) -> None:
        """Remove requests older than the window."""
        current_time = time.time()
        cutoff_time = current_time - window_seconds
        
        while client_requests and client_requests[0] < cutoff_time:
            client_requests.popleft()
    
    def is_allowed(self, request: Request) -> tuple[bool, Optional[dict]]:
        """
        Check if request is allowed based on rate limiting rules.
        
        Args:
            request: FastAPI request object
            
        Returns:
            tuple: (is_allowed, rate_limit_info)
        """
        client_id = self._get_client_id(request)
        path = request.url.path
        max_requests, window_seconds = self._get_rate_limit_rule(path)
        
        current_time = time.time()
        client_requests = self.clients[client_id]
        
        # Clean old requests
        self._clean_old_requests(client_requests, window_seconds)
        
        # Check if limit is exceeded
        if len(client_requests) >= max_requests:
            # Calculate reset time
            oldest_request = client_requests[0]
            reset_time = oldest_request + window_seconds
            
            rate_limit_info = {
                "limit": max_requests,
                "remaining": 0,
                "reset": int(reset_time),
                "window_seconds": window_seconds
            }
            
            logger.warning(
                "Rate limit exceeded",
                client_id=client_id,
                path=path,
                requests_count=len(client_requests),
                max_requests=max_requests,
                window_seconds=window_seconds
            )
            
            return False, rate_limit_info
        
        # Add current request
        client_requests.append(current_time)
        
        # Calculate remaining requests
        remaining = max_requests - len(client_requests)
        
        rate_limit_info = {
            "limit": max_requests,
            "remaining": remaining,
            "reset": int(current_time + window_seconds),
            "window_seconds": window_seconds
        }
        
        return True, rate_limit_info


# Global rate limiter instance
rate_limiter = RateLimiter()


async def rate_limiting_middleware(request: Request, call_next):
    """
    Rate limiting middleware function.
    
    Args:
        request: FastAPI request object
        call_next: Next middleware/route handler
        
    Returns:
        Response object
        
    Raises:
        HTTPException: If rate limit is exceeded
    """
    # Skip rate limiting for health checks and static files
    if request.url.path.startswith(("/health", "/docs", "/redoc", "/openapi.json")):
        response = await call_next(request)
        return response
    
    # Check rate limit
    is_allowed, rate_limit_info = rate_limiter.is_allowed(request)
    
    if not is_allowed:
        logger.warning(
            "Request blocked by rate limiter",
            client_ip=request.client.host if request.client else "unknown",
            path=request.url.path,
            method=request.method
        )
        
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail={
                "message": "Rate limit exceeded",
                "limit": rate_limit_info["limit"],
                "window_seconds": rate_limit_info["window_seconds"],
                "reset": rate_limit_info["reset"]
            },
            headers={
                "X-RateLimit-Limit": str(rate_limit_info["limit"]),
                "X-RateLimit-Remaining": str(rate_limit_info["remaining"]),
                "X-RateLimit-Reset": str(rate_limit_info["reset"]),
                "Retry-After": str(rate_limit_info["window_seconds"])
            }
        )
    
    # Process request
    response = await call_next(request)
    
    # Add rate limit headers to response
    response.headers["X-RateLimit-Limit"] = str(rate_limit_info["limit"])
    response.headers["X-RateLimit-Remaining"] = str(rate_limit_info["remaining"])
    response.headers["X-RateLimit-Reset"] = str(rate_limit_info["reset"])
    
    return response


def add_rate_limiting_middleware(app: FastAPI) -> None:
    """
    Add rate limiting middleware to FastAPI application.
    
    Args:
        app: FastAPI application instance
    """
    logger.info("Adding rate limiting middleware")
    app.middleware("http")(rate_limiting_middleware)
