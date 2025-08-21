"""Application configuration settings."""
import os
from typing import List, Optional
from pydantic_settings import BaseSettings
from pydantic import Field


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""
    
    # Database Configuration
    mongodb_url: str = Field(default="mongodb://localhost:27017", env="MONGODB_URL")
    database_name: str = Field(default="ai_meetings", env="DATABASE_NAME")
    
    # JWT Configuration
    secret_key: str = Field(..., env="SECRET_KEY")
    algorithm: str = Field(default="HS256", env="ALGORITHM")
    access_token_expire_minutes: int = Field(default=30, env="ACCESS_TOKEN_EXPIRE_MINUTES")
    
    # Google Gemini API
    gemini_api_key: str = Field(..., env="GEMINI_API_KEY")
    
    # Redis Configuration
    redis_url: str = Field(default="redis://localhost:6379", env="REDIS_URL")
    
    # File Upload Configuration
    max_file_size: int = Field(default=104857600, env="MAX_FILE_SIZE")  # 100MB
    upload_dir: str = Field(default="./uploads", env="UPLOAD_DIR")
    allowed_extensions: str = Field(default="mp3,wav,aac,mp4,mov,avi", env="ALLOWED_EXTENSIONS")
    
    # CORS Configuration
    allowed_origins: str = Field(
        default="http://localhost:3000,http://localhost:5173", 
        env="ALLOWED_ORIGINS"
    )
    
    # Application Configuration
    debug: bool = Field(default=False, env="DEBUG")
    host: str = Field(default="0.0.0.0", env="HOST")
    port: int = Field(default=8000, env="PORT")
    
    # Logging
    log_level: str = Field(default="INFO", env="LOG_LEVEL")
    
    class Config:
        env_file = ".env"
        case_sensitive = False
    
    @property
    def allowed_origins_list(self) -> List[str]:
        """Convert comma-separated origins to list."""
        return [origin.strip() for origin in self.allowed_origins.split(",")]
    
    @property
    def allowed_extensions_list(self) -> List[str]:
        """Convert comma-separated extensions to list."""
        return [ext.strip().lower() for ext in self.allowed_extensions.split(",")]


# Global settings instance
settings = Settings()


def get_settings() -> Settings:
    """Dependency for getting settings in FastAPI."""
    return settings
