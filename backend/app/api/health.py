"""Health check endpoints for monitoring application status."""
from fastapi import APIRouter, status, HTTPException
from datetime import datetime
import structlog

from app.database import ping_database
from app.config import settings

logger = structlog.get_logger(__name__)
router = APIRouter(prefix="/health", tags=["health"])


@router.get("/", response_model=dict)
async def health_check() -> dict:
    """
    Basic health check endpoint.
    
    Returns:
        dict: Application health status
    """
    return {
        "status": "healthy",
        "timestamp": datetime.utcnow().isoformat(),
        "version": "1.0.0"
    }


@router.get("/detailed", response_model=dict)
async def detailed_health_check() -> dict:
    """
    Detailed health check including database connectivity.
    
    Returns:
        dict: Detailed health status
        
    Raises:
        HTTPException: If critical services are unavailable
    """
    try:
        logger.debug("Performing detailed health check")
        
        # Check database connectivity
        db_healthy = await ping_database()
        
        # Basic service checks
        checks = {
            "database": {
                "status": "healthy" if db_healthy else "unhealthy",
                "connected": db_healthy
            },
            "gemini_api": {
                "status": "configured" if settings.gemini_api_key else "not_configured",
                "configured": bool(settings.gemini_api_key)
            },
            "file_storage": {
                "status": "healthy",
                "upload_dir": settings.upload_dir
            }
        }
        
        # Determine overall health
        overall_healthy = db_healthy and bool(settings.gemini_api_key)
        
        health_data = {
            "status": "healthy" if overall_healthy else "degraded",
            "timestamp": datetime.utcnow().isoformat(),
            "version": "1.0.0",
            "checks": checks,
            "config": {
                "debug": settings.debug,
                "max_file_size_mb": settings.max_file_size // (1024 * 1024),
                "allowed_extensions": settings.allowed_extensions_list
            }
        }
        
        if not overall_healthy:
            logger.warning("Health check shows degraded status", checks=checks)
            # Return 503 for degraded health
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail=health_data
            )
        
        logger.debug("Health check passed")
        return health_data
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error("Health check failed", error=str(e))
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail={
                "status": "unhealthy",
                "timestamp": datetime.utcnow().isoformat(),
                "error": str(e)
            }
        )


@router.get("/ready", response_model=dict)
async def readiness_check() -> dict:
    """
    Readiness check for container orchestration.
    
    Returns:
        dict: Service readiness status
        
    Raises:
        HTTPException: If service is not ready
    """
    try:
        # Check critical dependencies
        db_ready = await ping_database()
        gemini_configured = bool(settings.gemini_api_key)
        
        if not (db_ready and gemini_configured):
            missing_deps = []
            if not db_ready:
                missing_deps.append("database")
            if not gemini_configured:
                missing_deps.append("gemini_api")
                
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail={
                    "ready": False,
                    "missing_dependencies": missing_deps,
                    "timestamp": datetime.utcnow().isoformat()
                }
            )
        
        return {
            "ready": True,
            "timestamp": datetime.utcnow().isoformat()
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error("Readiness check failed", error=str(e))
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail={
                "ready": False,
                "error": str(e),
                "timestamp": datetime.utcnow().isoformat()
            }
        )


@router.get("/live", response_model=dict)
async def liveness_check() -> dict:
    """
    Liveness check for container orchestration.
    Simple check that the application is running.
    
    Returns:
        dict: Application liveness status
    """
    return {
        "alive": True,
        "timestamp": datetime.utcnow().isoformat()
    }
