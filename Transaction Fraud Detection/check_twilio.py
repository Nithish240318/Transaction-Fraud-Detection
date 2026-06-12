import os
from dotenv import load_dotenv
load_dotenv()

sid = os.environ.get('TWILIO_ACCOUNT_SID')
token = os.environ.get('TWILIO_AUTH_TOKEN')
twilio_num = os.environ.get('TWILIO_PHONE_NUMBER')

print(f"SID: {sid}")
print(f"Token: {token[:8]}...")
print(f"Phone: {twilio_num}")
print()

# Check if these are TEST credentials
if 'test' in token.lower() or sid.startswith('AC') and len(token) == 32:
    print("NOTE: You provided TEST credentials (Auth Token).")
    print("Test credentials CANNOT send real SMS messages.")
    print()
    print("To fix this, you need your LIVE credentials from Twilio:")
    print("1. Go to https://console.twilio.com/")
    print("2. On the dashboard, find 'Account SID' and 'Auth Token'")
    print("3. Make sure NOT to use 'Test Credentials' tab")
    print("4. Copy the LIVE Auth Token (click 'Show' to reveal it)")
    print()

# Try sending a test message to see exact error
from twilio.rest import Client
try:
    client = Client(sid, token)
    message = client.messages.create(
        body="Test OTP: 1234",
        from_=twilio_num,
        to="+917702859009"
    )
    print(f"SUCCESS! Message SID: {message.sid}")
except Exception as e:
    error_str = str(e)
    print(f"ERROR: {error_str}")
    print()
    if "not a valid" in error_str or "not message-capable" in error_str:
        print("DIAGNOSIS: Your Twilio FROM number cannot send to India.")
        print("FIX: Buy a number with international SMS capability, or use Twilio Verify API.")
    elif "403" in error_str or "Test" in error_str:
        print("DIAGNOSIS: You are using TEST credentials.")
        print("FIX: Use your LIVE Account SID and Auth Token from the Twilio console.")
    elif "unverified" in error_str.lower():
        print("DIAGNOSIS: Trial account - destination number not verified.")
        print("FIX: Verify +919945575989 in Twilio console under Verified Caller IDs.")
    elif "21408" in error_str:
        print("DIAGNOSIS: India geo permissions not enabled.")
        print("FIX: Enable India in Messaging > Geo Permissions.")
