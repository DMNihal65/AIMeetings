"""File handling service for upload, validation, and storage."""
import os
import aiofiles
from pathlib import Path
from typing import List, Tuple
import uuid
import mimetypes
from fastapi import HTTPException, status, UploadFile
import structlog

from app.config import settings

logger = structlog.get_logger(__name__)


class FileService:
    """Service for handling file operations."""
    
    def __init__(self):
        self.upload_dir = Path(settings.upload_dir)
        self.max_file_size = settings.max_file_size
        self.allowed_extensions = settings.allowed_extensions_list
        
        # Create upload directory if it doesn't exist
        self.upload_dir.mkdir(parents=True, exist_ok=True)
    
    def _validate_file_type(self, filename: str, content_type: str) -> bool:
        """
        Validate file type based on extension and MIME type.
        
        Args:
            filename: Original filename
            content_type: MIME type from upload
            
        Returns:
            bool: True if file type is allowed
        """
        # Check file extension
        file_extension = filename.lower().split('.')[-1] if '.' in filename else ''
        if file_extension not in self.allowed_extensions:
            logger.warning("File rejected due to extension", 
                          filename=filename, extension=file_extension)
            return False
        
        # Check MIME type (basic validation)
        allowed_mime_prefixes = ['audio/', 'video/']
        if not any(content_type.startswith(prefix) for prefix in allowed_mime_prefixes):
            logger.warning("File rejected due to MIME type", 
                          filename=filename, content_type=content_type)
            return False
        
        return True
    
    def _validate_file_size(self, file_size: int) -> bool:
        """
        Validate file size.
        
        Args:
            file_size: Size of file in bytes
            
        Returns:
            bool: True if file size is within limits
        """
        if file_size > self.max_file_size:
            logger.warning("File rejected due to size", 
                          file_size=file_size, max_size=self.max_file_size)
            return False
        return True
    
    def _generate_unique_filename(self, original_filename: str, user_id: str) -> str:
        """
        Generate a unique filename to prevent conflicts.
        
        Args:
            original_filename: Original uploaded filename
            user_id: ID of the user uploading the file
            
        Returns:
            str: Unique filename
        """
        # Extract file extension
        file_extension = ""
        if '.' in original_filename:
            file_extension = "." + original_filename.split('.')[-1].lower()
        
        # Generate unique filename with user prefix
        unique_id = str(uuid.uuid4())
        return f"user_{user_id}_{unique_id}{file_extension}"
    
    def _get_user_directory(self, user_id: str) -> Path:
        """
        Get or create user-specific directory.
        
        Args:
            user_id: User's unique identifier
            
        Returns:
            Path: Path to user's directory
        """
        user_dir = self.upload_dir / f"user_{user_id}"
        user_dir.mkdir(exist_ok=True)
        return user_dir
    
    async def validate_and_save_file(
        self, 
        file: UploadFile, 
        user_id: str
    ) -> Tuple[str, str, int]:
        """
        Validate and save uploaded file.
        
        Args:
            file: Uploaded file object
            user_id: ID of the user uploading the file
            
        Returns:
            Tuple[str, str, int]: (file_path, original_filename, file_size)
            
        Raises:
            HTTPException: If validation fails or save operation fails
        """
        try:
            # Basic validation
            if not file.filename:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="No filename provided"
                )
            
            # Read file content to get size and validate
            content = await file.read()
            file_size = len(content)
            
            # Validate file size
            if not self._validate_file_size(file_size):
                raise HTTPException(
                    status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
                    detail=f"File too large. Maximum size is {self.max_file_size // (1024*1024)}MB"
                )
            
            # Validate file type
            content_type = file.content_type or "application/octet-stream"
            if not self._validate_file_type(file.filename, content_type):
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"File type not allowed. Allowed extensions: {', '.join(self.allowed_extensions)}"
                )
            
            # Generate unique filename and get user directory
            unique_filename = self._generate_unique_filename(file.filename, user_id)
            user_dir = self._get_user_directory(user_id)
            file_path = user_dir / unique_filename
            
            # Save file
            async with aiofiles.open(file_path, 'wb') as f:
                await f.write(content)
            
            logger.info("File saved successfully", 
                       user_id=user_id,
                       original_filename=file.filename,
                       saved_path=str(file_path),
                       file_size=file_size)
            
            return str(file_path), file.filename, file_size
            
        except HTTPException:
            raise
        except Exception as e:
            logger.error("File save failed", 
                        user_id=user_id,
                        filename=file.filename if file.filename else "unknown",
                        error=str(e))
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to save file"
            )
    
    async def delete_file(self, file_path: str) -> bool:
        """
        Delete a file from storage.
        
        Args:
            file_path: Path to the file to delete
            
        Returns:
            bool: True if file was deleted successfully
        """
        try:
            file_path_obj = Path(file_path)
            if file_path_obj.exists():
                file_path_obj.unlink()
                logger.info("File deleted successfully", file_path=file_path)
                return True
            else:
                logger.warning("File not found for deletion", file_path=file_path)
                return False
        except Exception as e:
            logger.error("File deletion failed", file_path=file_path, error=str(e))
            return False
    
    def get_file_info(self, file_path: str) -> dict:
        """
        Get information about a stored file.
        
        Args:
            file_path: Path to the file
            
        Returns:
            dict: File information
        """
        try:
            file_path_obj = Path(file_path)
            if not file_path_obj.exists():
                return {"exists": False}
            
            stat = file_path_obj.stat()
            mime_type, _ = mimetypes.guess_type(str(file_path_obj))
            
            return {
                "exists": True,
                "size": stat.st_size,
                "mime_type": mime_type,
                "created_at": stat.st_ctime,
                "modified_at": stat.st_mtime
            }
        except Exception as e:
            logger.error("Failed to get file info", file_path=file_path, error=str(e))
            return {"exists": False, "error": str(e)}


# Global file service instance
file_service = FileService()


def get_file_service() -> FileService:
    """Dependency for getting file service."""
    return file_service
