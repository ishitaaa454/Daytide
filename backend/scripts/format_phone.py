"""
Helper script to format your phone number for WhatsApp/Twilio
"""
import re

def format_whatsapp_number(phone_number, country_code=None):
    """
    Format a phone number for Twilio WhatsApp
    
    Args:
        phone_number: Phone number in any format
        country_code: Optional country code (e.g., '1' for US, '91' for India)
    
    Returns:
        Formatted number in whatsapp:+[country][number] format
    """
    # Remove all non-digit characters
    digits = re.sub(r'\D', '', phone_number)
    
    # If country code is provided, ensure it's included
    if country_code:
        country_code = re.sub(r'\D', '', str(country_code))
        # Remove country code if already present
        if digits.startswith(country_code):
            digits = digits[len(country_code):]
        # Add country code
        digits = country_code + digits
    
    # Format as whatsapp:+[number]
    formatted = f"whatsapp:+{digits}"
    return formatted

def main():
    print("=" * 50)
    print("WhatsApp Phone Number Formatter")
    print("=" * 50)
    print("\nThis script helps you format your phone number for Twilio WhatsApp")
    print("Format: whatsapp:+[country code][phone number]\n")
    
    # Get phone number
    phone = input("Enter your phone number (any format): ").strip()
    
    # Get country code
    print("\nCommon country codes:")
    print("  US/Canada: 1")
    print("  India: 91")
    print("  UK: 44")
    print("  Australia: 61")
    print("  Germany: 49")
    print("  France: 33")
    
    country = input("\nEnter your country code (or press Enter to auto-detect): ").strip()
    
    if not country:
        # Try to detect from number
        digits = re.sub(r'\D', '', phone)
        if len(digits) == 10:
            print("\n⚠️  Detected 10-digit number. Assuming US (+1)")
            country = "1"
        elif len(digits) > 10:
            # Might already include country code
            print(f"\n⚠️  Number has {len(digits)} digits. If it includes country code, we'll use it.")
            country = None
        else:
            print("\n❌ Could not auto-detect. Please enter country code.")
            country = input("Country code: ").strip()
    
    # Format the number
    formatted = format_whatsapp_number(phone, country)
    
    print("\n" + "=" * 50)
    print("✅ Formatted Number:")
    print("=" * 50)
    print(f"\n{formatted}\n")
    print("Copy this to your .env file:")
    print(f"TWILIO_WHATSAPP_TO={formatted}\n")
    
    # Also show Twilio FROM format (sandbox)
    print("For Twilio WhatsApp Sandbox (FROM number):")
    print("TWILIO_WHATSAPP_FROM=whatsapp:+14155238886\n")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\nCancelled.")
    except Exception as e:
        print(f"\n❌ Error: {e}")

