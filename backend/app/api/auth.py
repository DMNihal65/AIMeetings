"""Authentication endpoints for user registration and login."""
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import HTTPBearer
import structlog

from app.models.user import User, UserCreate, UserLogin, UserResponse, Token
from app.core.security import verify_password, get_password_hash, create_access_token
from app.core.deps import get_current_user

logger = structlog.get_logger(__name__)
router = APIRouter(prefix="/auth", tags=["authentication"])


@router.post("/signup", response_model=Token, status_code=status.HTTP_201_CREATED)
async def signup(user_data: UserCreate) -> Token:
    """
    Register a new user account.
    
    Args:
        user_data: User registration data (email and password)
        
    Returns:
        Token: JWT access token for the new user
        
    Raises:
        HTTPException: If email already exists or registration fails
    """
    try:
        # Check if user already exists
        existing_user = await User.find_one(User.email == user_data.email)
        if existing_user:
            logger.warning("Signup attempt with existing email", email=user_data.email)
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Email already registered"
            )
        
        # Hash the password
        hashed_password = get_password_hash(user_data.password)
        
        # Create new user
        new_user = User(
            email=user_data.email,
            hashed_password=hashed_password
        )
        
        # Save to database
        await new_user.insert()
        
        # Create access token
        access_token = create_access_token(data={"sub": str(new_user.id)})
        
        logger.info("New user registered successfully", 
                   user_id=str(new_user.id), 
                   email=new_user.email)
        
        return Token(access_token=access_token, token_type="bearer")
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error("User registration failed", email=user_data.email, error=str(e))
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Registration failed. Please try again."
        )


@router.post("/login", response_model=Token)
async def login(user_data: UserLogin) -> Token:
    """
    Authenticate a user and return access token.
    
    Args:
        user_data: User login credentials (email and password)
        
    Returns:
        Token: JWT access token for authenticated user
        
    Raises:
        HTTPException: If credentials are invalid
    """
    try:
        # Find user by email
        user = await User.find_one(User.email == user_data.email)
        if not user:
            logger.warning("Login attempt with non-existent email", email=user_data.email)
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid email or password"
            )
        
        # Verify password
        if not verify_password(user_data.password, user.hashed_password):
            logger.warning("Login attempt with incorrect password", 
                          email=user_data.email, user_id=str(user.id))
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid email or password"
            )
        
        # Check if user is active
        if not user.is_active:
            logger.warning("Login attempt by inactive user", 
                          email=user_data.email, user_id=str(user.id))
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Account is inactive"
            )
        
        # Create access token
        access_token = create_access_token(data={"sub": str(user.id)})
        
        logger.info("User logged in successfully", 
                   user_id=str(user.id), 
                   email=user.email)
        
        return Token(access_token=access_token, token_type="bearer")
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error("Login failed", email=user_data.email, error=str(e))
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Login failed. Please try again."
        )


@router.get("/me", response_model=UserResponse)
async def get_current_user_info(
    current_user: User = Depends(get_current_user)
) -> UserResponse:
    """
    Get current authenticated user information.
    
    Args:
        current_user: Current authenticated user from dependency
        
    Returns:
        UserResponse: User information (without sensitive data)
    """
    logger.debug("User profile requested", user_id=str(current_user.id))
    
    return UserResponse(
        id=str(current_user.id),
        email=current_user.email,
        created_at=current_user.created_at,
        is_active=current_user.is_active
    )


@router.post("/verify-token", response_model=UserResponse)
async def verify_token_endpoint(
    current_user: User = Depends(get_current_user)
) -> UserResponse:
    """
    Verify if the provided token is valid and return user info.
    This endpoint can be used by frontend to check token validity.
    
    Args:
        current_user: Current authenticated user from dependency
        
    Returns:
        UserResponse: User information if token is valid
    """
    logger.debug("Token verification requested", user_id=str(current_user.id))
    
    return UserResponse(
        id=str(current_user.id),
        email=current_user.email,
        created_at=current_user.created_at,
        is_active=current_user.is_active
    )
