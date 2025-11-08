"""
Quick script to send a test WhatsApp message immediately
"""
import os
from dotenv import load_dotenv
from twilio.rest import Client

# Load environment variables
load_dotenv()

def send_test_message():
    """Send a test WhatsApp message"""
    print("=" * 60)
    print("WhatsApp Test Message Sender")
    print("=" * 60)
    
    # Get credentials from environment
    account_sid = os.getenv('TWILIO_ACCOUNT_SID')
    auth_token = os.getenv('TWILIO_AUTH_TOKEN')
    from_number = os.getenv('TWILIO_WHATSAPP_FROM')
    to_number = os.getenv('TWILIO_WHATSAPP_TO')
    
    # Check if credentials are set
    if not account_sid or account_sid == 'your_twilio_account_sid':
        print("\n[ERROR] Twilio Account SID not configured!")
        print("\nQuick Setup:")
        print("1. Go to: https://www.twilio.com/try-twilio")
        print("2. Sign up (free $15.50 credit)")
        print("3. Get Account SID and Auth Token from dashboard")
        print("4. Update your .env file or run: python -m backend.scripts.update_env")
        print("\nSee README.md for detailed Twilio sandbox instructions")
        return False
    
    if not auth_token or auth_token == 'your_twilio_auth_token':
        print("\n[ERROR] Twilio Auth Token not configured!")
        print("Update your .env file with your Twilio credentials")
        return False
    
    if not from_number or 'your' in from_number.lower():
        print("\n[ERROR] Twilio WhatsApp From number not configured!")
        print("Should be: whatsapp:+14155238886 (sandbox number)")
        return False
    
    if not to_number or 'your' in to_number.lower() or '1234567890' in to_number:
        print("\n[ERROR] Your WhatsApp number not configured!")
        print("Format: whatsapp:+919876543210 (your number)")
        print("Run: python format_phone.py to format your number")
        return False
    
    # Get message
    print(f"\nSending to: {to_number}")
    print(f"From: {from_number}")
    
    try:
        message = input("\nEnter message to send (or press Enter for default): ").strip()
    except EOFError:
        message = ""
    if not message:
        message = f"Hello! This is a test message from your WhatsApp bot! 🤖\n\nYour bot is working! 🎉"
    
    try:
        # Initialize Twilio client
        client = Client(account_sid, auth_token)
        
        print(f"\nSending message: {message[:50]}...")
        
        # Send message
        message_obj = client.messages.create(
            body=message,
            from_=from_number,
            to=to_number
        )
        
        print("\n" + "=" * 60)
        print("[SUCCESS] Message sent successfully!")
        print("=" * 60)
        print(f"Message SID: {message_obj.sid}")
        print(f"Status: {message_obj.status}")
        print(f"\nCheck your WhatsApp! You should receive the message shortly.")
        print("\nIf you don't receive it:")
        print("1. Make sure you joined the Twilio sandbox")
        print("2. Check Twilio Console - Monitor - Logs")
        print("3. Verify your phone number format is correct")
        
        return True
        
    except Exception as e:
        print("\n" + "=" * 60)
        print("[ERROR] Failed to send message")
        print("=" * 60)
        print(f"Error: {e}")
        print("\nTroubleshooting:")
        print("1. Check your Twilio credentials are correct")
        print("2. Make sure you joined the WhatsApp sandbox")
        print("3. Verify phone number format: whatsapp:+[country][number]")
        print("4. Check Twilio Console for error details")
        return False

if __name__ == "__main__":
    try:
        send_test_message()
    except KeyboardInterrupt:
        print("\n\n[CANCELLED]")
    except Exception as e:
        print(f"\n[ERROR] Unexpected error: {e}")

