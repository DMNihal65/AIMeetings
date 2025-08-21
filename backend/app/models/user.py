"""User model for authentication and user management."""
from datetime import datetime
from typing import Optional
from beanie import Document, Indexed
from pydantic import BaseModel, EmailStr, Field


class User(Document):
    """User document model for MongoDB."""
    
    email: Indexed(EmailStr, unique=True) = Field(..., description="User's email address")
    hashed_password: str = Field(..., description="Hashed password")
    created_at: datetime = Field(default_factory=datetime.utcnow, description="Account creation timestamp")
    is_active: bool = Field(default=True, description="Whether the user account is active")
    
    class Settings:
        name = "users"  # MongoDB collection name
        indexes = [
            "email",  # Index for faster email lookups
        ]
    
    class Config:
        # Allow population by field name and alias
        populate_by_name = True
        # JSON schema extra
        json_schema_extra = {
            "example": {
                "email": "user@example.com",
                "hashed_password": "$2b$12$...",
                "created_at": "2024-01-01T00:00:00Z",
                "is_active": True
            }
        }


class UserCreate(BaseModel):
    """Schema for user creation."""
    email: EmailStr = Field(..., description="User's email address")
    password: str = Field(..., min_length=8, description="User's password (minimum 8 characters)")


class UserLogin(BaseModel):
    """Schema for user login."""
    email: EmailStr = Field(..., description="User's email address")
    password: str = Field(..., description="User's password")


class UserResponse(BaseModel):
    """Schema for user response (without sensitive data)."""
    id: str = Field(..., description="User's unique identifier")
    email: EmailStr = Field(..., description="User's email address")
    created_at: datetime = Field(..., description="Account creation timestamp")
    is_active: bool = Field(..., description="Whether the user account is active")
    
    class Config:
        from_attributes = True


class Token(BaseModel):
    """Schema for JWT token response."""
    access_token: str = Field(..., description="JWT access token")
    token_type: str = Field(default="bearer", description="Token type")


class TokenData(BaseModel):
    """Schema for token data."""
    user_id: Optional[str] = Field(None, description="User ID from token")
