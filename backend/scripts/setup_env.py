"""
Helper script to create .env file from template
"""
import os

def create_env_file():
    """Create .env file from user input"""
    print("WhatsApp Bot - Environment Setup")
    print("=" * 40)
    
    env_vars = {}
    
    # Twilio Configuration
    print("\n--- Twilio Configuration ---")
    env_vars['TWILIO_ACCOUNT_SID'] = input("Twilio Account SID: ").strip()
    env_vars['TWILIO_AUTH_TOKEN'] = input("Twilio Auth Token: ").strip()
    env_vars['TWILIO_WHATSAPP_FROM'] = input("Twilio WhatsApp From (e.g., whatsapp:+14155238886): ").strip()
    env_vars['TWILIO_WHATSAPP_TO'] = input("Your WhatsApp Number (e.g., whatsapp:+1234567890): ").strip()
    
    # OpenAI Configuration
    print("\n--- OpenAI Configuration ---")
    env_vars['OPENAI_API_KEY'] = input("OpenAI API Key: ").strip()
    env_vars['OPENAI_MODEL'] = input("OpenAI Model (default: gpt-4-turbo-preview): ").strip() or "gpt-4-turbo-preview"
    
    # MongoDB Configuration
    print("\n--- MongoDB Configuration ---")
    env_vars['MONGODB_URI'] = input("MongoDB URI (default: mongodb://localhost:27017): ").strip() or "mongodb://localhost:27017"
    env_vars['MONGODB_DB_NAME'] = input("MongoDB Database Name (default: whatsapp_bot): ").strip() or "whatsapp_bot"
    
    # Application Configuration
    print("\n--- Application Configuration ---")
    env_vars['USER_NAME'] = input("Your Name (default: Ishita): ").strip() or "Ishita"
    env_vars['USER_TIMEZONE'] = input("Your Timezone (default: America/New_York): ").strip() or "America/New_York"
    env_vars['DAILY_MESSAGE_HOUR'] = input("Daily Message Hour (default: 10): ").strip() or "10"
    env_vars['DAILY_MESSAGE_MINUTE'] = input("Daily Message Minute (default: 30): ").strip() or "30"
    
    # Optional
    env_vars['NLP_CONFIDENCE_THRESHOLD'] = "0.3"
    
    # Write to .env file
    env_content = "\n".join([f"{key}={value}" for key, value in env_vars.items()])
    
    with open(".env", "w") as f:
        f.write(env_content)
    
    print("\n✅ .env file created successfully!")
    print("\nNext steps:")
    print("1. Review the .env file and make any adjustments")
    print("2. Install dependencies: pip install -r requirements.txt")
    print("3. Start MongoDB (if using local instance)")
    print("4. Run the application: python run.py")
    print("5. Set up webhook URL in Twilio console")


if __name__ == "__main__":
    if os.path.exists(".env"):
        response = input(".env file already exists. Overwrite? (y/n): ").strip().lower()
        if response != 'y':
            print("Cancelled.")
            exit(0)
    
    create_env_file()

