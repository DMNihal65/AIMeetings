"""Analysis model for storing meeting analysis results."""
from datetime import datetime
from typing import List, Optional, Dict, Any
from enum import Enum
from beanie import Document, Link, PydanticObjectId
from pydantic import BaseModel, Field

from app.models.user import User


class AnalysisStatus(str, Enum):
    """Analysis processing status."""
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"


class ActionItem(BaseModel):
    """Schema for action items extracted from meetings."""
    task: str = Field(..., description="Description of the task")
    assignee: Optional[str] = Field(None, description="Person assigned to the task")
    deadline: Optional[str] = Field(None, description="Deadline for the task")
    priority: Optional[str] = Field(None, description="Priority level (high, medium, low)")


class Analysis(Document):
    """Analysis document model for MongoDB."""
    
    user_id: PydanticObjectId = Field(..., description="ID of the user who owns this analysis")
    filename: str = Field(..., description="Original filename of the uploaded file")
    file_path: str = Field(..., description="Path to the stored file")
    file_size: int = Field(..., description="File size in bytes")
    mime_type: str = Field(..., description="MIME type of the uploaded file")
    
    status: AnalysisStatus = Field(default=AnalysisStatus.PENDING, description="Processing status")
    
    # AI Analysis Results
    transcript: Optional[str] = Field(None, description="Full transcript of the meeting")
    summary: Optional[str] = Field(None, description="AI-generated summary")
    action_items: List[ActionItem] = Field(default_factory=list, description="Extracted action items")
    key_decisions: List[str] = Field(default_factory=list, description="Key decisions made")
    
    # Metadata
    processing_started_at: Optional[datetime] = Field(None, description="When processing started")
    processing_completed_at: Optional[datetime] = Field(None, description="When processing completed")
    created_at: datetime = Field(default_factory=datetime.utcnow, description="Creation timestamp")
    updated_at: datetime = Field(default_factory=datetime.utcnow, description="Last update timestamp")
    
    # Error handling
    error_message: Optional[str] = Field(None, description="Error message if processing failed")
    
    class Settings:
        name = "analyses"  # MongoDB collection name
        indexes = [
            "user_id",  # Index for user's analyses lookup
            "status",   # Index for status filtering
            "created_at",  # Index for chronological sorting
        ]
    
    class Config:
        # Allow population by field name and alias
        populate_by_name = True
        # JSON schema extra
        json_schema_extra = {
            "example": {
                "user_id": "64f123456789abcdef123456",
                "filename": "meeting_recording.mp3",
                "file_path": "/uploads/user123/meeting_recording_123.mp3",
                "file_size": 5242880,
                "mime_type": "audio/mpeg",
                "status": "completed",
                "transcript": "Meeting transcript here...",
                "summary": "Brief meeting summary...",
                "action_items": [
                    {
                        "task": "Complete project report",
                        "assignee": "John Doe",
                        "deadline": "Friday"
                    }
                ],
                "key_decisions": [
                    "Decided to use FastAPI for backend",
                    "Agreed on weekly standup meetings"
                ]
            }
        }


class AnalysisCreate(BaseModel):
    """Schema for creating a new analysis."""
    filename: str = Field(..., description="Original filename")
    file_size: int = Field(..., description="File size in bytes")
    mime_type: str = Field(..., description="MIME type")


class AnalysisResponse(BaseModel):
    """Schema for analysis response."""
    id: str = Field(..., description="Analysis unique identifier")
    filename: str = Field(..., description="Original filename")
    status: AnalysisStatus = Field(..., description="Processing status")
    created_at: datetime = Field(..., description="Creation timestamp")
    updated_at: datetime = Field(..., description="Last update timestamp")
    
    class Config:
        from_attributes = True


class AnalysisDetailResponse(AnalysisResponse):
    """Schema for detailed analysis response including results."""
    transcript: Optional[str] = Field(None, description="Full transcript")
    summary: Optional[str] = Field(None, description="AI-generated summary")
    action_items: List[ActionItem] = Field(default_factory=list, description="Action items")
    key_decisions: List[str] = Field(default_factory=list, description="Key decisions")
    processing_started_at: Optional[datetime] = Field(None, description="Processing start time")
    processing_completed_at: Optional[datetime] = Field(None, description="Processing completion time")
    error_message: Optional[str] = Field(None, description="Error message if failed")


class AnalysisListResponse(BaseModel):
    """Schema for paginated analysis list response."""
    analyses: List[AnalysisResponse] = Field(..., description="List of analyses")
    total: int = Field(..., description="Total number of analyses")
    page: int = Field(..., description="Current page number")
    page_size: int = Field(..., description="Number of items per page")
    total_pages: int = Field(..., description="Total number of pages")
