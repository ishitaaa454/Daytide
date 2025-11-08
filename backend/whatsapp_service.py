"""
WhatsApp service using Twilio API for sending and receiving messages
"""
from twilio.rest import Client
from twilio.base.exceptions import TwilioRestException
from .config import settings
from typing import Optional
import logging

logger = logging.getLogger(__name__)


class WhatsAppService:
    """Service for handling WhatsApp messages via Twilio"""
    
    def __init__(self):
        self.client = Client(settings.twilio_account_sid, settings.twilio_auth_token)
        self.from_number = settings.twilio_whatsapp_from
        self.to_number = settings.twilio_whatsapp_to
    
    def send_message(self, message_body: str, to_number: Optional[str] = None) -> bool:
        """
        Send a WhatsApp message
        
        Args:
            message_body: The message text to send
            to_number: Optional recipient number (defaults to configured number)
        
        Returns:
            bool: True if message sent successfully, False otherwise
        """
        try:
            recipient = to_number or self.to_number
            message = self.client.messages.create(
                body=message_body,
                from_=self.from_number,
                to=recipient
            )
            logger.info(f"Message sent successfully. SID: {message.sid}")
            return True
        except TwilioRestException as e:
            logger.error(f"Twilio error sending message: {e}")
            return False
        except Exception as e:
            logger.error(f"Unexpected error sending message: {e}")
            return False
    
    def send_greeting(self) -> bool:
        """Send the daily greeting message"""
        greetings = [
            f"Good morning, {settings.user_name}! How are you feeling today? 😊",
            f"Hey {settings.user_name}! Just thought I'd say hi 😊 How's your morning going?",
            f"Morning! Hope you're having a great start to your day, {settings.user_name}! How are you?",
            f"Hi there! Good morning, {settings.user_name}! What's on your mind today?",
        ]
        
        import random
        greeting = random.choice(greetings)
        return self.send_message(greeting)
    
    def send_story(self, story: str) -> bool:
        """Send a story message"""
        story_intros = [
            "You won't believe what happened! ",
            "I have a funny story to share! ",
            "Something interesting happened today! ",
            "Want to hear something cool? ",
        ]
        
        import random
        intro = random.choice(story_intros)
        full_message = intro + story
        return self.send_message(full_message)

