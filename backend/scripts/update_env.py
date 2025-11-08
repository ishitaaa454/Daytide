"""
Helper script to update .env file with MongoDB and Twilio credentials
"""
import os
import re

def update_env_file():
    """Update .env file with user-provided credentials"""
    env_file = ".env"
    
    if not os.path.exists(env_file):
        print(f"[ERROR] {env_file} file not found!")
        return
    
    print("=" * 60)
    print("WhatsApp Bot - Environment Configuration Updater")
    print("=" * 60)
    print("\nThis script will help you update your .env file with credentials.")
    print("Press Enter to skip any field you don't want to update.\n")
    
    # Read current .env file
    with open(env_file, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # MongoDB Configuration
    print("--- MongoDB Configuration ---")
    mongodb_uri = input("MongoDB URI (or press Enter to skip): ").strip()
    if mongodb_uri:
        # Update MONGODB_URI
        content = re.sub(
            r'MONGODB_URI=.*',
            f'MONGODB_URI={mongodb_uri}',
            content
        )
        print("[OK] MongoDB URI updated")
    
    mongodb_db = input("MongoDB Database Name (or press Enter to skip): ").strip()
    if mongodb_db:
        content = re.sub(
            r'MONGODB_DB_NAME=.*',
            f'MONGODB_DB_NAME={mongodb_db}',
            content
        )
        print("[OK] MongoDB Database Name updated")
    
    # Twilio Configuration
    print("\n--- Twilio Configuration ---")
    twilio_sid = input("Twilio Account SID (or press Enter to skip): ").strip()
    if twilio_sid:
        content = re.sub(
            r'TWILIO_ACCOUNT_SID=.*',
            f'TWILIO_ACCOUNT_SID={twilio_sid}',
            content
        )
        print("[OK] Twilio Account SID updated")
    
    twilio_token = input("Twilio Auth Token (or press Enter to skip): ").strip()
    if twilio_token:
        content = re.sub(
            r'TWILIO_AUTH_TOKEN=.*',
            f'TWILIO_AUTH_TOKEN={twilio_token}',
            content
        )
        print("[OK] Twilio Auth Token updated")
    
    twilio_from = input("Twilio WhatsApp From (e.g., whatsapp:+14155238886) (or press Enter to skip): ").strip()
    if twilio_from:
        content = re.sub(
            r'TWILIO_WHATSAPP_FROM=.*',
            f'TWILIO_WHATSAPP_FROM={twilio_from}',
            content
        )
        print("[OK] Twilio WhatsApp From updated")
    
    twilio_to = input("Your WhatsApp Number (e.g., whatsapp:+919876543210) (or press Enter to skip): ").strip()
    if twilio_to:
        content = re.sub(
            r'TWILIO_WHATSAPP_TO=.*',
            f'TWILIO_WHATSAPP_TO={twilio_to}',
            content
        )
        print("[OK] Twilio WhatsApp To updated")
    
    # Write updated content
    with open(env_file, 'w', encoding='utf-8') as f:
        f.write(content)
    
    print("\n" + "=" * 60)
    print("[SUCCESS] .env file updated successfully!")
    print("=" * 60)
    print("\nNext steps:")
    print("1. (Optional) Run: python -m backend.scripts.fix_mongodb_uri")
    print("2. Start the bot: python run.py")
    print("3. Send a quick test message: python -m backend.scripts.send_test_message")
    print("\n")

if __name__ == "__main__":
    try:
        update_env_file()
    except KeyboardInterrupt:
        print("\n\n[CANCELLED] Update cancelled by user.")
    except Exception as e:
        print(f"\n[ERROR] An error occurred: {e}")

