"""
GPT service for generating natural, contextual responses
DEPRECATED: Use llm_service.py instead for multi-provider support
This file is kept for backward compatibility - it wraps the unified LLM service
"""
from .llm_service import LLMService
from typing import List, Dict, Optional
import logging

logger = logging.getLogger(__name__)


class GPTService:
    """Service for generating responses - wraps the unified LLM service for backward compatibility"""
    
    def __init__(self):
        # Use the unified LLM service
        self.llm_service = LLMService()
        self.system_prompt = self.llm_service.system_prompt

    def generate_response(self, user_message: str, conversation_history: List[Dict], 
                         memories: Dict[str, str] = None) -> str:
        """Generate a contextual response (delegates to LLM service)"""
        return self.llm_service.generate_response(user_message, conversation_history, memories)
    
    def generate_story(self) -> str:
        """Generate a short, relatable story (delegates to LLM service)"""
        return self.llm_service.generate_story()
    
    def extract_memory(self, user_message: str, conversation_context: List[Dict]) -> Optional[Dict[str, str]]:
        """Extract important information to remember (delegates to LLM service)"""
        return self.llm_service.extract_memory(user_message, conversation_context)

