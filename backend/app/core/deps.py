"""FastAPI dependencies for authentication and authorization."""
from typing import Optional
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from beanie import PydanticObjectId
import structlog

from app.core.security import verify_token, create_credentials_exception
from app.models.user import User
from app.models.analysis import Analysis

logger = structlog.get_logger(__name__)

# HTTP Bearer scheme for JWT tokens
security = HTTPBearer()


async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security)
) -> User:
    """
    Dependency to get the current authenticated user.
    
    Args:
        credentials: HTTP Bearer credentials containing JWT token
        
    Returns:
        User: The authenticated user
        
    Raises:
        HTTPException: If token is invalid or user not found
    """
    token = credentials.credentials
    
    # Verify token and get user ID
    user_id = verify_token(token)
    if user_id is None:
        logger.warning("Invalid token provided")
        raise create_credentials_exception("Invalid authentication token")
    
    try:
        # Convert string ID to PydanticObjectId and find user
        user = await User.get(PydanticObjectId(user_id))
        if user is None:
            logger.warning("User not found", user_id=user_id)
            raise create_credentials_exception("User not found")
        
        if not user.is_active:
            logger.warning("Inactive user attempted access", user_id=user_id)
            raise create_credentials_exception("Inactive user")
        
        logger.debug("User authenticated successfully", user_id=user_id, email=user.email)
        return user
        
    except Exception as e:
        logger.error("User authentication failed", user_id=user_id, error=str(e))
        raise create_credentials_exception("Authentication failed")


async def get_current_active_user(
    current_user: User = Depends(get_current_user)
) -> User:
    """
    Dependency to get current active user (already filtered by get_current_user).
    This is kept for consistency with common FastAPI patterns.
    """
    return current_user


async def verify_analysis_ownership(
    analysis_id: str,
    current_user: User = Depends(get_current_user)
) -> Analysis:
    """
    Dependency to verify that an analysis belongs to the current user.
    
    Args:
        analysis_id: The analysis ID to check
        current_user: Current authenticated user
        
    Returns:
        Analysis: The analysis if user owns it
        
    Raises:
        HTTPException: If analysis not found or user doesn't own it
    """
    try:
        # Convert string ID to PydanticObjectId
        analysis_object_id = PydanticObjectId(analysis_id)
    except Exception:
        logger.warning("Invalid analysis ID format", analysis_id=analysis_id)
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid analysis ID format"
        )
    
    try:
        # Find the analysis
        analysis = await Analysis.get(analysis_object_id)
        if analysis is None:
            logger.warning("Analysis not found", analysis_id=analysis_id)
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Analysis not found"
            )
        
        # Check ownership
        if analysis.user_id != current_user.id:
            logger.warning(
                "User attempted to access analysis they don't own",
                user_id=str(current_user.id),
                analysis_id=analysis_id,
                analysis_owner=str(analysis.user_id)
            )
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You don't have permission to access this analysis"
            )
        
        logger.debug(
            "Analysis ownership verified",
            user_id=str(current_user.id),
            analysis_id=analysis_id
        )
        return analysis
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error("Analysis ownership verification failed", error=str(e))
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to verify analysis ownership"
        )


# Optional user dependency (for endpoints that work with or without auth)
async def get_optional_user(
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(
        HTTPBearer(auto_error=False)
    )
) -> Optional[User]:
    """
    Dependency to get the current user if authenticated, None otherwise.
    Useful for endpoints that have different behavior for authenticated vs anonymous users.
    """
    if credentials is None:
        return None
    
    try:
        return await get_current_user(credentials)
    except HTTPException:
        return None
