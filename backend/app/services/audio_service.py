"""Audio transcription service using OpenAI Whisper."""
import os
import asyncio
import tempfile
import subprocess
from pathlib import Path
from typing import Optional
import whisper
import structlog

logger = structlog.get_logger(__name__)


class AudioTranscriptionService:
    """Service for transcribing audio files using OpenAI Whisper."""
    
    def __init__(self):
        """Initialize the audio transcription service."""
        self.model = None
        self.model_name = "base"  # Available: tiny, base, small, medium, large
        self._load_model()
    
    def _load_model(self) -> None:
        """Load the Whisper model."""
        try:
            logger.info("Loading Whisper model", model=self.model_name)
            self.model = whisper.load_model(self.model_name)
            logger.info("Whisper model loaded successfully", model=self.model_name)
        except Exception as e:
            logger.error("Failed to load Whisper model", error=str(e))
            raise Exception(f"Failed to initialize audio transcription: {str(e)}")
    
    def _check_ffmpeg_available(self) -> bool:
        """
        Check if FFmpeg is available on the system.
        
        Returns:
            bool: True if FFmpeg is available
        """
        try:
            subprocess.run(['ffmpeg', '-version'], 
                         capture_output=True, 
                         check=True, 
                         timeout=10)
            return True
        except (subprocess.CalledProcessError, FileNotFoundError, subprocess.TimeoutExpired):
            return False
    
    def _extract_audio_from_video(self, input_path: str, output_path: str) -> None:
        """
        Extract audio from video file using ffmpeg.
        
        Args:
            input_path: Path to input video file
            output_path: Path to output audio file
            
        Raises:
            Exception: If audio extraction fails
        """
        try:
            logger.info("Extracting audio from video", 
                       input_path=input_path, 
                       output_path=output_path)
            
            # Check if FFmpeg is available
            if not self._check_ffmpeg_available():
                raise Exception(
                    "FFmpeg is not installed or not available in PATH. "
                    "Please install FFmpeg to process video files. "
                    "For Windows: Download from https://ffmpeg.org/download.html "
                    "or install via chocolatey: 'choco install ffmpeg'"
                )
            
            # Use ffmpeg command directly
            cmd = [
                'ffmpeg',
                '-i', input_path,
                '-acodec', 'pcm_s16le',
                '-ac', '1',
                '-ar', '16000',
                '-y',  # Overwrite output file
                output_path
            ]
            
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=300  # 5 minute timeout
            )
            
            if result.returncode != 0:
                error_msg = result.stderr or result.stdout or "Unknown FFmpeg error"
                raise Exception(f"FFmpeg failed: {error_msg}")
            
            logger.info("Audio extraction completed successfully")
            
        except subprocess.TimeoutExpired:
            raise Exception("Audio extraction timed out (file too large or complex)")
        except Exception as e:
            logger.error("Audio extraction failed", error=str(e))
            raise Exception(f"Audio extraction failed: {str(e)}")
    
    def _is_video_file(self, file_path: str) -> bool:
        """
        Check if file is a video file based on extension.
        
        Args:
            file_path: Path to the file
            
        Returns:
            bool: True if file is video format
        """
        video_extensions = {'.mp4', '.avi', '.mov', '.mkv', '.wmv', '.flv', '.webm'}
        file_ext = Path(file_path).suffix.lower()
        return file_ext in video_extensions
    
    def _is_audio_file(self, file_path: str) -> bool:
        """
        Check if file is an audio file based on extension.
        
        Args:
            file_path: Path to the file
            
        Returns:
            bool: True if file is audio format
        """
        audio_extensions = {'.mp3', '.wav', '.aac', '.m4a', '.ogg', '.flac'}
        file_ext = Path(file_path).suffix.lower()
        return file_ext in audio_extensions
    
    async def transcribe_file(self, file_path: str) -> str:
        """
        Transcribe audio or video file to text.
        
        Args:
            file_path: Path to the audio or video file
            
        Returns:
            str: Transcribed text
            
        Raises:
            Exception: If transcription fails
        """
        if not self.model:
            raise Exception("Whisper model not loaded")
        
        try:
            logger.info("Starting file transcription", file_path=file_path)
            
            # Check if file exists
            if not os.path.exists(file_path):
                raise Exception(f"File not found: {file_path}")
            
            # Determine if we need to extract audio from video
            audio_file_path = file_path
            temp_audio_file = None
            
            if self._is_video_file(file_path):
                # Create temporary audio file
                temp_audio_file = tempfile.NamedTemporaryFile(
                    suffix='.wav', 
                    delete=False
                )
                temp_audio_file.close()
                audio_file_path = temp_audio_file.name
                
                # Extract audio from video
                self._extract_audio_from_video(file_path, audio_file_path)
                logger.info("Audio extracted from video file")
            
            elif not self._is_audio_file(file_path):
                raise Exception(f"Unsupported file format: {Path(file_path).suffix}")
            
            # Transcribe the audio file
            logger.info("Starting Whisper transcription", audio_file=audio_file_path)
            
            # Run transcription in thread pool to avoid blocking
            loop = asyncio.get_event_loop()
            result = await loop.run_in_executor(
                None, 
                self.model.transcribe, 
                audio_file_path
            )
            
            # Extract transcript text
            transcript = result["text"].strip()
            
            # Clean up temporary file if created
            if temp_audio_file and os.path.exists(audio_file_path):
                try:
                    os.unlink(audio_file_path)
                    logger.debug("Temporary audio file cleaned up")
                except Exception as cleanup_error:
                    logger.warning("Failed to cleanup temporary file", 
                                 error=str(cleanup_error))
            
            logger.info("Transcription completed successfully", 
                       transcript_length=len(transcript),
                       original_file=file_path)
            
            return transcript
            
        except Exception as e:
            logger.error("Transcription failed", 
                        file_path=file_path, 
                        error=str(e))
            
            # Clean up temporary file on error
            if temp_audio_file and os.path.exists(temp_audio_file.name):
                try:
                    os.unlink(temp_audio_file.name)
                except Exception:
                    pass
            
            raise Exception(f"Transcription failed: {str(e)}")
    
    def get_model_info(self) -> dict:
        """
        Get information about the loaded model.
        
        Returns:
            dict: Model information
        """
        return {
            "model_name": self.model_name,
            "model_loaded": self.model is not None,
            "supported_audio_formats": [".mp3", ".wav", ".aac", ".m4a", ".ogg", ".flac"],
            "supported_video_formats": [".mp4", ".avi", ".mov", ".mkv", ".wmv", ".flv", ".webm"]
        }


# Global audio service instance
audio_service = AudioTranscriptionService()


def get_audio_service() -> AudioTranscriptionService:
    """Dependency for getting audio transcription service."""
    return audio_service
