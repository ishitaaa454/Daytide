"""
Scheduler service for daily message triggers
"""
from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.cron import CronTrigger
import pytz
from .config import settings
from .whatsapp_service import WhatsAppService
from .gpt_service import GPTService
from .database import db
import logging
import random

logger = logging.getLogger(__name__)


class SchedulerService:
    """Service for scheduling daily messages and stories"""
    
    def __init__(self):
        self.scheduler = BackgroundScheduler(timezone=pytz.timezone(settings.user_timezone))
        self.whatsapp = WhatsAppService()
        self.gpt = GPTService()
        self.story_sent_today = False
    
    def start(self):
        """Start the scheduler"""
        # Schedule daily greeting at 10:30 AM
        self.scheduler.add_job(
            func=self.send_daily_greeting,
            trigger=CronTrigger(
                hour=settings.daily_message_hour,
                minute=settings.daily_message_minute,
                timezone=pytz.timezone(settings.user_timezone)
            ),
            id='daily_greeting',
            name='Send daily greeting at 10:30 AM',
            replace_existing=True
        )
        
        # Schedule story check (randomly between 2-6 PM)
        self.scheduler.add_job(
            func=self.send_random_story,
            trigger=CronTrigger(
                hour=14,  # 2 PM
                minute=0,
                timezone=pytz.timezone(settings.user_timezone)
            ),
            id='random_story',
            name='Send random story in afternoon',
            replace_existing=True
        )
        
        self.scheduler.start()
        logger.info("Scheduler started successfully")
    
    def stop(self):
        """Stop the scheduler"""
        self.scheduler.shutdown()
        logger.info("Scheduler stopped")
    
    def send_daily_greeting(self):
        """Send the daily greeting message"""
        try:
            logger.info("Sending daily greeting...")
            
            # Get yesterday's summary for continuity
            yesterday_summary = db.get_yesterday_summary(settings.twilio_whatsapp_to)
            
            # Generate greeting (could be enhanced with GPT to include yesterday's context)
            import random
            greetings = [
                f"Good morning, {settings.user_name}! How are you feeling today? 😊",
                f"Hey {settings.user_name}! Just thought I'd say hi 😊 How's your morning going?",
                f"Morning! Hope you're having a great start to your day, {settings.user_name}! How are you?",
                f"Hi there! Good morning, {settings.user_name}! What's on your mind today?",
            ]
            greeting_message = random.choice(greetings)
            
            # Send greeting
            success = self.whatsapp.send_message(greeting_message)
            
            if success:
                # Save the greeting message
                db.save_message(
                    from_number=settings.twilio_whatsapp_from,
                    message_body=greeting_message,
                    is_bot=True,
                    metadata={"type": "daily_greeting"}
                )
                
                # Reset story flag for new day
                self.story_sent_today = False
                
                logger.info("Daily greeting sent successfully")
            else:
                logger.error("Failed to send daily greeting")
                
        except Exception as e:
            logger.error(f"Error in send_daily_greeting: {e}")
    
    def send_random_story(self):
        """Send a random story (30% chance)"""
        try:
            # Only send story once per day and with 30% probability
            if self.story_sent_today or random.random() > 0.3:
                return
            
            logger.info("Generating and sending story...")
            story = self.gpt.generate_story()
            success = self.whatsapp.send_story(story)
            
            if success:
                self.story_sent_today = True
                db.save_message(
                    from_number=settings.twilio_whatsapp_from,
                    message_body=story,
                    is_bot=True,
                    metadata={"type": "story"}
                )
                logger.info("Story sent successfully")
            else:
                logger.error("Failed to send story")
                
        except Exception as e:
            logger.error(f"Error in send_random_story: {e}")

