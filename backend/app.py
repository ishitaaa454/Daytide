"""
Main FastAPI application for WhatsApp Bot
"""
from fastapi import FastAPI, Request, Form
from fastapi.responses import PlainTextResponse
from twilio.twiml.messaging_response import MessagingResponse
from .whatsapp_service import WhatsAppService
from .gpt_service import GPTService
from .database import db
from .scheduler_service import SchedulerService
from .config import settings
import logging
from typing import Optional

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Initialize services
app = FastAPI(title="WhatsApp Daily Bot")
whatsapp_service = WhatsAppService()
gpt_service = GPTService()
scheduler_service = SchedulerService()


@app.on_event("startup")
async def startup_event():
    """Start the scheduler when the app starts"""
    logger.info("Starting WhatsApp Bot application...")
    scheduler_service.start()
    logger.info("Application started successfully")


@app.on_event("shutdown")
async def shutdown_event():
    """Stop the scheduler when the app shuts down"""
    logger.info("Shutting down WhatsApp Bot application...")
    scheduler_service.stop()
    logger.info("Application shut down successfully")


@app.get("/")
async def root():
    """Health check endpoint"""
    return {
        "status": "online",
        "service": "WhatsApp Daily Bot",
        "user": settings.user_name
    }


@app.post("/webhook")
async def webhook(request: Request):
    """
    Webhook endpoint for receiving WhatsApp messages from Twilio
    """
    try:
        # Parse form data from Twilio
        form_data = await request.form()
        incoming_message = form_data.get("Body", "").strip()
        from_number = form_data.get("From", "")
        to_number = form_data.get("To", "")
        
        logger.info(f"Received message from {from_number}: {incoming_message}")
        
        # Save incoming message
        db.save_message(
            from_number=from_number,
            message_body=incoming_message,
            is_bot=False
        )
        
        # Get conversation history for context
        conversation_history = db.get_recent_conversations(from_number, limit=10)
        
        # Get saved memories
        memories = db.get_all_memories(from_number)
        
        # Generate response using GPT
        bot_response = gpt_service.generate_response(
            user_message=incoming_message,
            conversation_history=conversation_history,
            memories=memories
        )
        
        # Extract and save any important memories
        extracted_memories = gpt_service.extract_memory(
            incoming_message,
            conversation_history
        )
        if extracted_memories:
            for key, value in extracted_memories.items():
                db.save_memory(from_number, key, value)
        
        # Save bot response
        db.save_message(
            from_number=from_number,
            message_body=bot_response,
            is_bot=True
        )
        
        # Send response via WhatsApp
        whatsapp_service.send_message(bot_response, to_number=from_number)
        
        # Return TwiML response (optional, for immediate response)
        response = MessagingResponse()
        response.message(bot_response)
        
        return PlainTextResponse(str(response), media_type="application/xml")
        
    except Exception as e:
        logger.error(f"Error processing webhook: {e}")
        response = MessagingResponse()
        response.message("Sorry, I encountered an error. Let me try again later!")
        return PlainTextResponse(str(response), media_type="application/xml")


@app.post("/send-test")
async def send_test_message():
    """Test endpoint to send a message manually"""
    try:
        success = whatsapp_service.send_greeting()
        return {"status": "success" if success else "failed"}
    except Exception as e:
        logger.error(f"Error sending test message: {e}")
        return {"status": "error", "message": str(e)}


@app.get("/conversations")
async def get_conversations(limit: int = 20):
    """Get recent conversations (for debugging/admin)"""
    try:
        conversations = db.get_recent_conversations(
            settings.twilio_whatsapp_to,
            limit=limit
        )
        return {"conversations": conversations}
    except Exception as e:
        logger.error(f"Error fetching conversations: {e}")
        return {"error": str(e)}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)

