"""
Example script showing how to interact with the bot services programmatically
This is useful for testing and understanding how the components work together
"""
from backend.whatsapp_service import WhatsAppService
from backend.gpt_service import GPTService
from backend.database import db
from backend.config import settings

def example_send_greeting():
    """Example: Send a greeting message"""
    print("Example: Sending greeting...")
    whatsapp = WhatsAppService()
    success = whatsapp.send_greeting()
    print(f"Greeting sent: {success}")

def example_generate_response():
    """Example: Generate a response to a user message"""
    print("\nExample: Generating response...")
    gpt = GPTService()
    
    # Simulate a user message
    user_message = "I'm feeling tired today"
    
    # Get conversation history
    conversation_history = db.get_recent_conversations(
        settings.twilio_whatsapp_to,
        limit=5
    )
    
    # Get memories
    memories = db.get_all_memories(settings.twilio_whatsapp_to)
    
    # Generate response
    response = gpt.generate_response(
        user_message=user_message,
        conversation_history=conversation_history,
        memories=memories
    )
    
    print(f"User: {user_message}")
    print(f"Bot: {response}")

def example_generate_story():
    """Example: Generate a story"""
    print("\nExample: Generating story...")
    gpt = GPTService()
    story = gpt.generate_story()
    print(f"Story: {story}")

def example_view_conversations():
    """Example: View recent conversations"""
    print("\nExample: Viewing recent conversations...")
    conversations = db.get_recent_conversations(
        settings.twilio_whatsapp_to,
        limit=10
    )
    
    for conv in conversations:
        sender = "Bot" if conv.get("is_bot") else "User"
        message = conv.get("message_body", "")
        timestamp = conv.get("timestamp", "")
        print(f"[{timestamp}] {sender}: {message}")

def example_save_and_retrieve_memory():
    """Example: Save and retrieve memories"""
    print("\nExample: Memory operations...")
    
    # Save a memory
    db.save_memory(
        settings.twilio_whatsapp_to,
        "favorite_color",
        "blue"
    )
    print("Saved memory: favorite_color = blue")
    
    # Retrieve memory
    color = db.get_memory(settings.twilio_whatsapp_to, "favorite_color")
    print(f"Retrieved memory: favorite_color = {color}")
    
    # Get all memories
    all_memories = db.get_all_memories(settings.twilio_whatsapp_to)
    print(f"All memories: {all_memories}")

if __name__ == "__main__":
    print("=" * 50)
    print("WhatsApp Bot - Example Usage")
    print("=" * 50)
    
    try:
        # Uncomment the examples you want to run:
        
        # example_send_greeting()
        # example_generate_response()
        # example_generate_story()
        # example_view_conversations()
        # example_save_and_retrieve_memory()
        
        print("\nUncomment the examples in the script to run them!")
        print("Make sure your .env file is configured first.")
        
    except Exception as e:
        print(f"Error: {e}")
        print("Make sure:")
        print("1. .env file is configured")
        print("2. All services are running (MongoDB, etc.)")
        print("3. API keys are valid")

