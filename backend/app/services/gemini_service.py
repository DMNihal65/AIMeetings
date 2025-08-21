"""Google Gemini AI service for audio transcription and analysis."""
import json
from typing import Dict, List, Optional, Tuple
import google.generativeai as genai
from google.generativeai.types import HarmCategory, HarmBlockThreshold
import structlog

from app.config import settings
from app.models.analysis import ActionItem

logger = structlog.get_logger(__name__)


class GeminiService:
    """Service for interacting with Google Gemini API."""
    
    def __init__(self):
        """Initialize Gemini service with API key."""
        if not settings.gemini_api_key:
            raise Exception("GEMINI_API_KEY is required but not provided in environment variables")
        
        genai.configure(api_key=settings.gemini_api_key)
        
        # Configure the model
        self.model = genai.GenerativeModel(
            model_name="gemini-1.5-flash",  # Using faster model to avoid quota issues
            safety_settings={
                HarmCategory.HARM_CATEGORY_HATE_SPEECH: HarmBlockThreshold.BLOCK_MEDIUM_AND_ABOVE,
                HarmCategory.HARM_CATEGORY_DANGEROUS_CONTENT: HarmBlockThreshold.BLOCK_MEDIUM_AND_ABOVE,
                HarmCategory.HARM_CATEGORY_SEXUALLY_EXPLICIT: HarmBlockThreshold.BLOCK_MEDIUM_AND_ABOVE,
                HarmCategory.HARM_CATEGORY_HARASSMENT: HarmBlockThreshold.BLOCK_MEDIUM_AND_ABOVE,
            }
        )
        
        # Generation configuration for better results
        self.generation_config = genai.types.GenerationConfig(
            temperature=0.1,  # Low temperature for more consistent results
            top_p=0.8,
            top_k=40,
            max_output_tokens=2048,  # Reduced to save quota
        )
        
        logger.info("Gemini service initialized successfully")
    
    # NOTE: Audio transcription is now handled by AudioTranscriptionService
    # This service only handles text analysis using Gemini API
    
    async def generate_summary(self, transcript: str) -> str:
        """
        Generate meeting summary from transcript.
        
        Args:
            transcript: Meeting transcript text
            
        Returns:
            str: Meeting summary (2-3 sentences)
            
        Raises:
            Exception: If summary generation fails
        """
        try:
            logger.info("Starting summary generation", transcript_length=len(transcript))
            
            summary_prompt = f"""
            Please provide a concise 2-3 sentence summary of this meeting transcript. Focus on:
            - Main topics discussed
            - Key outcomes or conclusions
            - Overall purpose of the meeting
            
            Keep it factual, neutral, and informative. Here's the transcript:
            
            {transcript}
            """
            
            response = self.model.generate_content(
                summary_prompt,
                generation_config=self.generation_config
            )
            
            if not response.text:
                raise Exception("No summary generated")
            
            summary = response.text.strip()
            logger.info("Summary generated successfully", summary_length=len(summary))
            
            return summary
            
        except Exception as e:
            logger.error("Summary generation failed", error=str(e))
            raise Exception(f"Summary generation failed: {str(e)}")
    
    async def extract_action_items(self, transcript: str) -> List[ActionItem]:
        """
        Extract action items from transcript.
        
        Args:
            transcript: Meeting transcript text
            
        Returns:
            List[ActionItem]: List of extracted action items
            
        Raises:
            Exception: If action item extraction fails
        """
        try:
            logger.info("Starting action items extraction", transcript_length=len(transcript))
            
            action_items_prompt = f"""
            Analyze this meeting transcript and extract action items. Look for:
            - Tasks that need to be completed
            - Assignments given to specific people
            - Deadlines mentioned
            - Follow-up items
            
            Return the result as a JSON array with objects containing:
            - "task": Description of the task
            - "assignee": Person assigned (use "Team" if no specific person mentioned)
            - "deadline": Deadline if mentioned (use null if not specified)
            - "priority": Priority level if mentioned (high/medium/low, use null if not specified)
            
            If no action items are found, return an empty array [].
            
            Transcript:
            {transcript}
            
            JSON Response:
            """
            
            response = self.model.generate_content(
                action_items_prompt,
                generation_config=self.generation_config
            )
            
            if not response.text:
                raise Exception("No action items response generated")
            
            # Try to parse JSON response
            try:
                # Clean up the response text
                response_text = response.text.strip()
                
                # Find JSON array in the response
                start_idx = response_text.find('[')
                end_idx = response_text.rfind(']') + 1
                
                if start_idx == -1 or end_idx == 0:
                    logger.warning("No JSON array found in action items response")
                    return []
                
                json_text = response_text[start_idx:end_idx]
                action_items_data = json.loads(json_text)
                
                # Convert to ActionItem objects
                action_items = []
                for item in action_items_data:
                    action_item = ActionItem(
                        task=item.get("task", ""),
                        assignee=item.get("assignee"),
                        deadline=item.get("deadline"),
                        priority=item.get("priority")
                    )
                    action_items.append(action_item)
                
                logger.info("Action items extracted successfully", 
                           count=len(action_items))
                return action_items
                
            except json.JSONDecodeError as e:
                logger.warning("Failed to parse action items JSON, returning empty list", 
                              error=str(e))
                return []
            
        except Exception as e:
            logger.error("Action items extraction failed", error=str(e))
            raise Exception(f"Action items extraction failed: {str(e)}")
    
    async def extract_key_decisions(self, transcript: str) -> List[str]:
        """
        Extract key decisions from transcript.
        
        Args:
            transcript: Meeting transcript text
            
        Returns:
            List[str]: List of key decisions made
            
        Raises:
            Exception: If key decisions extraction fails
        """
        try:
            logger.info("Starting key decisions extraction", transcript_length=len(transcript))
            
            decisions_prompt = f"""
            Analyze this meeting transcript and identify key decisions that were made. Look for:
            - Concrete decisions or agreements reached
            - Choices made between alternatives
            - Strategic directions decided
            - Policies or procedures agreed upon
            - Resource allocations decided
            
            Format each decision as a clear, concise bullet point starting with "Decided to" or "Agreed to".
            If no clear decisions were made, return "No specific decisions were recorded."
            
            Transcript:
            {transcript}
            
            Key Decisions:
            """
            
            response = self.model.generate_content(
                decisions_prompt,
                generation_config=self.generation_config
            )
            
            if not response.text:
                raise Exception("No decisions response generated")
            
            decisions_text = response.text.strip()
            
            # Parse decisions into list
            if "No specific decisions were recorded." in decisions_text:
                decisions = []
            else:
                # Split by lines and clean up
                lines = decisions_text.split('\n')
                decisions = []
                
                for line in lines:
                    line = line.strip()
                    # Remove bullet points and numbering
                    line = line.lstrip('•-*123456789. ')
                    if line and len(line) > 5:  # Skip very short lines
                        decisions.append(line)
            
            logger.info("Key decisions extracted successfully", count=len(decisions))
            return decisions
            
        except Exception as e:
            logger.error("Key decisions extraction failed", error=str(e))
            raise Exception(f"Key decisions extraction failed: {str(e)}")
    
    async def analyze_transcript(self, transcript: str) -> Tuple[str, List[ActionItem], List[str]]:
        """
        Analyze transcript text to extract summary, action items, and decisions.
        
        Args:
            transcript: Meeting transcript text
            
        Returns:
            Tuple containing:
            - summary: Meeting summary
            - action_items: List of action items  
            - key_decisions: List of key decisions
            
        Raises:
            Exception: If analysis fails
        """
        try:
            logger.info("Starting transcript analysis", transcript_length=len(transcript))
            
            # Generate summary
            summary = await self.generate_summary(transcript)
            
            # Extract action items
            action_items = await self.extract_action_items(transcript)
            
            # Extract key decisions
            key_decisions = await self.extract_key_decisions(transcript)
            
            logger.info("Transcript analysis finished successfully",
                       summary_length=len(summary),
                       action_items_count=len(action_items),
                       decisions_count=len(key_decisions))
            
            return summary, action_items, key_decisions
            
        except Exception as e:
            logger.error("Transcript analysis failed", error=str(e))
            raise


# Global Gemini service instance
gemini_service = GeminiService()


def get_gemini_service() -> GeminiService:
    """Dependency for getting Gemini service."""
    return gemini_service
