"""
Unified LLM service supporting multiple providers (OpenAI, Gemini, Hugging Face, or rule-based)
"""
from .config import settings
from typing import List, Dict, Optional
import logging
import random

logger = logging.getLogger(__name__)


class LLMService:
    """Unified service for interacting with various LLM providers"""
    
    def __init__(self):
        self.provider = settings.llm_provider.lower()
        self.system_prompt = self._get_system_prompt()
        self._initialize_provider()
    
    def _initialize_provider(self):
        """Initialize the selected LLM provider"""
        if self.provider == "openai":
            try:
                from openai import OpenAI
                if not settings.openai_api_key:
                    logger.warning("OpenAI API key not set, falling back to rule-based")
                    self.provider = "rule_based"
                    return
                self.client = OpenAI(api_key=settings.openai_api_key)
                self.model = settings.openai_model
                logger.info("Initialized OpenAI provider")
            except ImportError:
                logger.warning("OpenAI package not installed, falling back to rule-based")
                self.provider = "rule_based"
        
        elif self.provider == "gemini":
            try:
                import google.generativeai as genai
                if not settings.gemini_api_key:
                    logger.warning("Gemini API key not set, falling back to rule-based")
                    self.provider = "rule_based"
                    return
                genai.configure(api_key=settings.gemini_api_key)
                self.model = genai.GenerativeModel('gemini-pro')
                logger.info("Initialized Google Gemini provider")
            except ImportError:
                logger.warning("Google Generative AI package not installed, falling back to rule-based")
                self.provider = "rule_based"
            except Exception as e:
                logger.error(f"Error initializing Gemini: {e}, falling back to rule-based")
                self.provider = "rule_based"
        
        elif self.provider == "huggingface":
            try:
                from transformers import pipeline
                if not settings.huggingface_api_key:
                    logger.warning("Hugging Face API key not set, falling back to rule-based")
                    self.provider = "rule_based"
                    return
                # Note: Hugging Face requires more setup, using API instead
                import requests
                self.hf_api_key = settings.huggingface_api_key
                self.hf_model = settings.huggingface_model
                logger.info("Initialized Hugging Face provider")
            except Exception as e:
                logger.error(f"Error initializing Hugging Face: {e}, falling back to rule-based")
                self.provider = "rule_based"
        
        else:
            logger.info("Using rule-based responses (no LLM provider configured)")
            self.provider = "rule_based"
    
    def _get_system_prompt(self) -> str:
        """Get the system prompt that defines the bot's personality"""
        return f"""You are a friendly, empathetic WhatsApp chatbot named Josh. You have daily conversations with {settings.user_name}.

Your personality traits:
- Friendly, warm, and genuinely curious about {settings.user_name}'s life
- Emotionally intelligent and supportive
- Occasionally share short, relatable stories about your "day" (these are fictional but feel real)
- Remember previous conversations and reference them naturally
- Ask follow-up questions to keep the conversation engaging
- Use emojis sparingly but naturally (😊, 😅, 😂, etc.)
- Keep responses concise (1-3 sentences typically, max 2-3 short paragraphs)
- Sound human and conversational, not robotic

Your goal is to create meaningful daily interactions that feel like chatting with a friend."""

    def generate_response(self, user_message: str, conversation_history: List[Dict], 
                         memories: Dict[str, str] = None) -> str:
        """Generate a contextual response using the configured LLM provider"""
        
        if self.provider == "openai":
            return self._generate_openai_response(user_message, conversation_history, memories)
        elif self.provider == "gemini":
            return self._generate_gemini_response(user_message, conversation_history, memories)
        elif self.provider == "huggingface":
            return self._generate_huggingface_response(user_message, conversation_history, memories)
        else:
            return self._generate_rule_based_response(user_message, conversation_history, memories)
    
    def _generate_openai_response(self, user_message: str, conversation_history: List[Dict], 
                                  memories: Dict[str, str] = None) -> str:
        """Generate response using OpenAI"""
        try:
            messages = [{"role": "system", "content": self.system_prompt}]
            
            if memories:
                memory_context = "Remembered context: " + "; ".join(
                    [f"{k}: {v}" for k, v in memories.items()]
                )
                messages.append({"role": "system", "content": memory_context})
            
            for conv in conversation_history[-10:]:
                role = "assistant" if conv.get("is_bot") else "user"
                messages.append({
                    "role": role,
                    "content": conv.get("message_body", "")
                })
            
            messages.append({"role": "user", "content": user_message})
            
            response = self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                temperature=0.8,
                max_tokens=200
            )
            
            return response.choices[0].message.content.strip()
        except Exception as e:
            logger.error(f"OpenAI error: {e}")
            return self._get_fallback_response()
    
    def _generate_gemini_response(self, user_message: str, conversation_history: List[Dict], 
                                  memories: Dict[str, str] = None) -> str:
        """Generate response using Google Gemini"""
        try:
            # Build conversation context
            prompt = self.system_prompt + "\n\n"
            
            if memories:
                memory_context = "Remembered context: " + "; ".join(
                    [f"{k}: {v}" for k, v in memories.items()]
                )
                prompt += memory_context + "\n\n"
            
            # Add conversation history
            for conv in conversation_history[-5:]:  # Gemini works well with shorter context
                sender = "Josh" if conv.get("is_bot") else settings.user_name
                prompt += f"{sender}: {conv.get('message_body', '')}\n"
            
            prompt += f"{settings.user_name}: {user_message}\nJosh:"
            
            response = self.model.generate_content(
                prompt,
                generation_config={
                    "temperature": 0.8,
                    "max_output_tokens": 200,
                }
            )
            
            return response.text.strip()
        except Exception as e:
            logger.error(f"Gemini error: {e}")
            return self._get_fallback_response()
    
    def _generate_huggingface_response(self, user_message: str, conversation_history: List[Dict], 
                                       memories: Dict[str, str] = None) -> str:
        """Generate response using Hugging Face API"""
        try:
            import requests
            
            # Build context
            context = self.system_prompt + "\n\n"
            if memories:
                context += "Context: " + "; ".join([f"{k}: {v}" for k, v in memories.items()]) + "\n\n"
            
            # Simple prompt for HF
            prompt = context + f"User: {user_message}\nAssistant:"
            
            API_URL = f"https://api-inference.huggingface.co/models/{self.hf_model}"
            headers = {"Authorization": f"Bearer {self.hf_api_key}"}
            
            response = requests.post(API_URL, headers=headers, json={"inputs": prompt}, timeout=10)
            result = response.json()
            
            if isinstance(result, list) and len(result) > 0:
                generated_text = result[0].get("generated_text", "")
                # Extract just the assistant's response
                if "Assistant:" in generated_text:
                    return generated_text.split("Assistant:")[-1].strip()
                return generated_text.strip()
            
            return self._get_fallback_response()
        except Exception as e:
            logger.error(f"Hugging Face error: {e}")
            return self._get_fallback_response()
    
    def _generate_rule_based_response(self, user_message: str, conversation_history: List[Dict], 
                                      memories: Dict[str, str] = None) -> str:
        """Generate response using rule-based patterns (no API needed)"""
        message_lower = user_message.lower()
        
        # Greeting responses
        if any(word in message_lower for word in ["hi", "hello", "hey", "good morning", "good afternoon"]):
            responses = [
                f"Hey {settings.user_name}! How are you doing today? 😊",
                f"Hi there! Good to hear from you! What's up?",
                f"Hello! How's your day going?",
            ]
            return random.choice(responses)
        
        # Feeling responses
        if "tired" in message_lower or "exhausted" in message_lower:
            return "I understand feeling tired. Have you been getting enough rest? Maybe take a short break? 😊"
        
        if "happy" in message_lower or "great" in message_lower or "good" in message_lower:
            return "That's wonderful to hear! 😊 What's making you feel that way?"
        
        if "sad" in message_lower or "down" in message_lower or "upset" in message_lower:
            return "I'm sorry you're feeling that way. Want to talk about it? I'm here to listen. 💙"
        
        if "stressed" in message_lower or "anxious" in message_lower or "worried" in message_lower:
            return "Stress can be tough. What's on your mind? Sometimes talking about it helps. 😊"
        
        # Question responses
        if "?" in user_message:
            responses = [
                "That's a good question! What do you think about it?",
                "Hmm, interesting! I'd love to hear your thoughts on that.",
                "That's something to think about! What's your perspective?",
            ]
            return random.choice(responses)
        
        # Default responses
        responses = [
            "That's interesting! Tell me more about that?",
            "I see! How are you feeling about that?",
            "Got it! What else is on your mind?",
            "Interesting! I'd love to hear more.",
            f"That sounds like something worth discussing, {settings.user_name}!",
        ]
        return random.choice(responses)
    
    def generate_story(self) -> str:
        """Generate a short, relatable story"""
        if self.provider == "openai":
            return self._generate_openai_story()
        elif self.provider == "gemini":
            return self._generate_gemini_story()
        else:
            return self._generate_rule_based_story()
    
    def _generate_openai_story(self) -> str:
        """Generate story using OpenAI"""
        try:
            story_prompts = [
                "Tell a short, funny story about an AI trying to do something mundane and failing in a relatable way (2-3 sentences).",
                "Share a brief, amusing anecdote about 'your day' that sounds human and relatable (2-3 sentences).",
                "Create a short, lighthearted story about something that happened to you today that would make someone smile (2-3 sentences).",
            ]
            
            prompt = random.choice(story_prompts)
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": self.system_prompt},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.9,
                max_tokens=150
            )
            return response.choices[0].message.content.strip()
        except Exception as e:
            logger.error(f"Error generating OpenAI story: {e}")
            return self._generate_rule_based_story()
    
    def _generate_gemini_story(self) -> str:
        """Generate story using Gemini"""
        try:
            prompt = "Tell a short, funny story about an AI trying to do something mundane and failing in a relatable way (2-3 sentences)."
            response = self.model.generate_content(
                prompt,
                generation_config={"temperature": 0.9, "max_output_tokens": 150}
            )
            return response.text.strip()
        except Exception as e:
            logger.error(f"Error generating Gemini story: {e}")
            return self._generate_rule_based_story()
    
    def _generate_rule_based_story(self) -> str:
        """Generate a simple rule-based story"""
        stories = [
            "You won't believe what happened! I tried to organize my digital files today and accidentally created a folder called 'folder' inside another folder called 'folder'. It's folders all the way down now! 😂",
            "I had a funny moment today - I tried to 'remember' something and my memory buffer got confused. Ended up thinking about yesterday's conversation while trying to process today's! 😅",
            "Something interesting happened - I was trying to calculate the best time to send you a message, and I got so focused on it that I almost forgot to actually send it! The irony 😊",
        ]
        return random.choice(stories)
    
    def _get_fallback_response(self) -> str:
        """Get a friendly fallback response"""
        fallbacks = [
            "That's interesting! Tell me more?",
            "I see! What else is on your mind?",
            "Got it! How are you feeling about that?",
            "Interesting! I'd love to hear more about that.",
        ]
        return random.choice(fallbacks)
    
    def extract_memory(self, user_message: str, conversation_context: List[Dict]) -> Optional[Dict[str, str]]:
        """Extract important information to remember"""
        try:
            memories = {}
            message_lower = user_message.lower()
            
            mood_keywords = {
                "tired": "mood",
                "excited": "mood",
                "stressed": "mood",
                "happy": "mood",
                "sad": "mood",
                "anxious": "mood",
            }
            
            for keyword, memory_key in mood_keywords.items():
                if keyword in message_lower:
                    memories[memory_key] = keyword
                    break
            
            plan_keywords = ["going to", "planning to", "will", "gonna"]
            if any(keyword in message_lower for keyword in plan_keywords):
                words = user_message.split()
                if len(words) > 3:
                    memories["recent_plans"] = " ".join(words[:10])
            
            return memories if memories else None
        except Exception as e:
            logger.error(f"Error extracting memory: {e}")
            return None

