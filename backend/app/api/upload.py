"""File upload endpoint for meeting analysis."""
from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File, BackgroundTasks
from datetime import datetime
import structlog

from app.models.user import User
from app.models.analysis import Analysis, AnalysisStatus, AnalysisResponse
from app.core.deps import get_current_user
from app.services.file_service import FileService, get_file_service
from app.services.audio_service import AudioTranscriptionService, get_audio_service
from app.services.gemini_service import GeminiService, get_gemini_service

logger = structlog.get_logger(__name__)
router = APIRouter(prefix="/upload", tags=["file upload"])


async def process_meeting_analysis(
    analysis_id: str,
    file_path: str,
    audio_service: AudioTranscriptionService,
    gemini_service: GeminiService
):
    """
    Background task to process meeting analysis.
    
    Args:
        analysis_id: ID of the analysis document
        file_path: Path to the uploaded file
        audio_service: Audio transcription service instance
        gemini_service: Gemini service instance for text analysis
    """
    try:
        logger.info("Starting background analysis processing", analysis_id=analysis_id)
        
        # Get analysis document
        from beanie import PydanticObjectId
        analysis = await Analysis.get(PydanticObjectId(analysis_id))
        if not analysis:
            logger.error("Analysis document not found", analysis_id=analysis_id)
            return
        
        # Update status to processing
        analysis.status = AnalysisStatus.PROCESSING
        analysis.processing_started_at = datetime.utcnow()
        await analysis.save()
        
        # Step 1: Transcribe audio/video file
        logger.info("Starting audio transcription", analysis_id=analysis_id)
        transcript = await audio_service.transcribe_file(file_path)
        
        # Step 2: Perform text analysis using Gemini
        logger.info("Starting text analysis", analysis_id=analysis_id)
        summary, action_items, key_decisions = await gemini_service.analyze_transcript(transcript)
        
        # Update analysis with results
        analysis.transcript = transcript
        analysis.summary = summary
        analysis.action_items = action_items
        analysis.key_decisions = key_decisions
        analysis.status = AnalysisStatus.COMPLETED
        analysis.processing_completed_at = datetime.utcnow()
        analysis.updated_at = datetime.utcnow()
        
        await analysis.save()
        
        logger.info("Background analysis processing completed successfully", 
                   analysis_id=analysis_id)
        
    except Exception as e:
        logger.error("Background analysis processing failed", 
                    analysis_id=analysis_id, 
                    error=str(e))
        
        # Update analysis with error status
        try:
            from beanie import PydanticObjectId
            analysis = await Analysis.get(PydanticObjectId(analysis_id))
            if analysis:
                analysis.status = AnalysisStatus.FAILED
                analysis.error_message = str(e)
                analysis.updated_at = datetime.utcnow()
                await analysis.save()
        except Exception as save_error:
            logger.error("Failed to save error status", 
                        analysis_id=analysis_id, 
                        error=str(save_error))


@router.post("/", response_model=AnalysisResponse, status_code=status.HTTP_201_CREATED)
async def upload_meeting_file(
    background_tasks: BackgroundTasks,
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
    file_service: FileService = Depends(get_file_service),
    audio_service: AudioTranscriptionService = Depends(get_audio_service),
    gemini_service: GeminiService = Depends(get_gemini_service)
) -> AnalysisResponse:
    """
    Upload a meeting file for AI analysis.
    
    Args:
        background_tasks: FastAPI background tasks
        file: Uploaded meeting file (audio/video)
        current_user: Current authenticated user
        file_service: File handling service
        gemini_service: Gemini AI service
        
    Returns:
        AnalysisResponse: Analysis metadata with processing status
        
    Raises:
        HTTPException: If file validation or save fails
    """
    try:
        logger.info("File upload initiated", 
                   user_id=str(current_user.id),
                   filename=file.filename,
                   content_type=file.content_type)
        
        # Validate and save file
        file_path, original_filename, file_size = await file_service.validate_and_save_file(
            file, str(current_user.id)
        )
        
        # Create analysis record
        analysis = Analysis(
            user_id=current_user.id,
            filename=original_filename,
            file_path=file_path,
            file_size=file_size,
            mime_type=file.content_type or "application/octet-stream",
            status=AnalysisStatus.PENDING
        )
        
        # Save to database
        await analysis.insert()
        
        # Start background processing
        background_tasks.add_task(
            process_meeting_analysis,
            str(analysis.id),
            file_path,
            audio_service,
            gemini_service
        )
        
        logger.info("Analysis created and background processing started",
                   analysis_id=str(analysis.id),
                   user_id=str(current_user.id),
                   filename=original_filename)
        
        return AnalysisResponse(
            id=str(analysis.id),
            filename=analysis.filename,
            status=analysis.status,
            created_at=analysis.created_at,
            updated_at=analysis.updated_at
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error("File upload failed", 
                    user_id=str(current_user.id),
                    filename=file.filename if file.filename else "unknown",
                    error=str(e))
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to process file upload"
        )


@router.get("/status", response_model=dict)
async def get_upload_limits(
    current_user: User = Depends(get_current_user),
    audio_service: AudioTranscriptionService = Depends(get_audio_service)
) -> dict:
    """
    Get upload limits and allowed file types.
    
    Args:
        current_user: Current authenticated user
        audio_service: Audio transcription service
        
    Returns:
        dict: Upload configuration information
    """
    from app.config import settings
    
    # Get audio service capabilities
    audio_info = audio_service.get_model_info()
    
    return {
        "max_file_size_bytes": settings.max_file_size,
        "max_file_size_mb": settings.max_file_size // (1024 * 1024),
        "allowed_extensions": settings.allowed_extensions_list,
        "allowed_mime_types": ["audio/*", "video/*"],
        "transcription_service": {
            "provider": "OpenAI Whisper",
            "model": audio_info["model_name"],
            "supported_audio_formats": audio_info["supported_audio_formats"],
            "supported_video_formats": audio_info["supported_video_formats"]
        },
        "analysis_service": {
            "provider": "Google Gemini",
            "capabilities": ["summary", "action_items", "key_decisions"]
        }
    }
