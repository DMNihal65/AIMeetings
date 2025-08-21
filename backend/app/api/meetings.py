"""Meeting analysis endpoints for retrieving and managing analyses."""
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, status, Query
import structlog

from app.models.user import User
from app.models.analysis import (
    Analysis, 
    AnalysisResponse, 
    AnalysisDetailResponse, 
    AnalysisListResponse,
    AnalysisStatus
)
from app.core.deps import get_current_user, verify_analysis_ownership

logger = structlog.get_logger(__name__)
router = APIRouter(prefix="/meetings", tags=["meetings"])


@router.get("/", response_model=AnalysisListResponse)
async def get_user_meetings(
    page: int = Query(1, ge=1, description="Page number"),
    page_size: int = Query(10, ge=1, le=50, description="Items per page"),
    status_filter: Optional[AnalysisStatus] = Query(None, description="Filter by status"),
    current_user: User = Depends(get_current_user)
) -> AnalysisListResponse:
    """
    Get paginated list of user's meeting analyses.
    
    Args:
        page: Page number (starts from 1)
        page_size: Number of items per page (1-50)
        status_filter: Optional filter by analysis status
        current_user: Current authenticated user
        
    Returns:
        AnalysisListResponse: Paginated list of analyses
    """
    try:
        logger.info("Fetching user meetings", 
                   user_id=str(current_user.id),
                   page=page,
                   page_size=page_size,
                   status_filter=status_filter)
        
        # Build query
        query = {"user_id": current_user.id}
        if status_filter:
            query["status"] = status_filter
        
        # Calculate skip value
        skip = (page - 1) * page_size
        
        # Get total count
        total = await Analysis.find(query).count()
        
        # Get analyses for current page
        analyses = await Analysis.find(query)\
            .sort([("created_at", -1)])\
            .skip(skip)\
            .limit(page_size)\
            .to_list()
        
        # Convert to response models
        analysis_responses = [
            AnalysisResponse(
                id=str(analysis.id),
                filename=analysis.filename,
                status=analysis.status,
                created_at=analysis.created_at,
                updated_at=analysis.updated_at
            )
            for analysis in analyses
        ]
        
        # Calculate total pages
        total_pages = (total + page_size - 1) // page_size
        
        logger.info("User meetings retrieved successfully",
                   user_id=str(current_user.id),
                   total=total,
                   page=page,
                   returned=len(analysis_responses))
        
        return AnalysisListResponse(
            analyses=analysis_responses,
            total=total,
            page=page,
            page_size=page_size,
            total_pages=total_pages
        )
        
    except Exception as e:
        logger.error("Failed to fetch user meetings",
                    user_id=str(current_user.id),
                    error=str(e))
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve meetings"
        )


@router.get("/status/{analysis_id}", response_model=AnalysisResponse)
async def get_analysis_status(
    analysis: Analysis = Depends(verify_analysis_ownership)
) -> AnalysisResponse:
    """
    Get processing status of a specific analysis.
    
    Args:
        analysis: Analysis document (verified ownership)
        
    Returns:
        AnalysisResponse: Analysis status and metadata
    """
    logger.debug("Analysis status requested", 
                analysis_id=str(analysis.id),
                status=analysis.status)
    
    return AnalysisResponse(
        id=str(analysis.id),
        filename=analysis.filename,
        status=analysis.status,
        created_at=analysis.created_at,
        updated_at=analysis.updated_at
    )


@router.get("/results/{analysis_id}", response_model=AnalysisDetailResponse)
async def get_analysis_results(
    analysis: Analysis = Depends(verify_analysis_ownership)
) -> AnalysisDetailResponse:
    """
    Get complete results of a completed analysis.
    
    Args:
        analysis: Analysis document (verified ownership)
        
    Returns:
        AnalysisDetailResponse: Complete analysis results
        
    Raises:
        HTTPException: If analysis is not completed
    """
    logger.info("Analysis results requested", 
               analysis_id=str(analysis.id),
               status=analysis.status)
    
    # Check if analysis is completed
    if analysis.status != AnalysisStatus.COMPLETED:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Analysis is not completed. Current status: {analysis.status}"
        )
    
    return AnalysisDetailResponse(
        id=str(analysis.id),
        filename=analysis.filename,
        status=analysis.status,
        created_at=analysis.created_at,
        updated_at=analysis.updated_at,
        transcript=analysis.transcript,
        summary=analysis.summary,
        action_items=analysis.action_items,
        key_decisions=analysis.key_decisions,
        processing_started_at=analysis.processing_started_at,
        processing_completed_at=analysis.processing_completed_at,
        error_message=analysis.error_message
    )


@router.delete("/{analysis_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_analysis(
    analysis: Analysis = Depends(verify_analysis_ownership)
):
    """
    Delete a user's analysis and associated file.
    
    Args:
        analysis: Analysis document (verified ownership)
        
    Returns:
        204 No Content on success
    """
    try:
        logger.info("Analysis deletion requested", 
                   analysis_id=str(analysis.id),
                   filename=analysis.filename)
        
        # Delete the file from storage
        from app.services.file_service import get_file_service
        file_service = get_file_service()
        file_deleted = await file_service.delete_file(analysis.file_path)
        
        if not file_deleted:
            logger.warning("File deletion failed but continuing with database deletion",
                          analysis_id=str(analysis.id),
                          file_path=analysis.file_path)
        
        # Delete the analysis document
        await analysis.delete()
        
        logger.info("Analysis deleted successfully", 
                   analysis_id=str(analysis.id))
        
    except Exception as e:
        logger.error("Analysis deletion failed",
                    analysis_id=str(analysis.id),
                    error=str(e))
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to delete analysis"
        )


@router.get("/stats", response_model=dict)
async def get_user_statistics(
    current_user: User = Depends(get_current_user)
) -> dict:
    """
    Get user's meeting analysis statistics.
    
    Args:
        current_user: Current authenticated user
        
    Returns:
        dict: User statistics
    """
    try:
        logger.debug("User statistics requested", user_id=str(current_user.id))
        
        # Get counts by status
        total_count = await Analysis.find({"user_id": current_user.id}).count()
        completed_count = await Analysis.find({
            "user_id": current_user.id, 
            "status": AnalysisStatus.COMPLETED
        }).count()
        processing_count = await Analysis.find({
            "user_id": current_user.id, 
            "status": AnalysisStatus.PROCESSING
        }).count()
        pending_count = await Analysis.find({
            "user_id": current_user.id, 
            "status": AnalysisStatus.PENDING
        }).count()
        failed_count = await Analysis.find({
            "user_id": current_user.id, 
            "status": AnalysisStatus.FAILED
        }).count()
        
        # Get most recent analysis
        recent_analysis = await Analysis.find({"user_id": current_user.id})\
            .sort([("created_at", -1)])\
            .limit(1)\
            .to_list()
        
        stats = {
            "total_analyses": total_count,
            "completed_analyses": completed_count,
            "processing_analyses": processing_count,
            "pending_analyses": pending_count,
            "failed_analyses": failed_count,
            "most_recent_analysis": None
        }
        
        if recent_analysis:
            recent = recent_analysis[0]
            stats["most_recent_analysis"] = {
                "id": str(recent.id),
                "filename": recent.filename,
                "status": recent.status,
                "created_at": recent.created_at
            }
        
        logger.debug("User statistics retrieved", 
                    user_id=str(current_user.id),
                    total=total_count)
        
        return stats
        
    except Exception as e:
        logger.error("Failed to get user statistics",
                    user_id=str(current_user.id),
                    error=str(e))
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve statistics"
        )
