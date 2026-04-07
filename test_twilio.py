from twilio.rest import Client

# 🔐 Twilio credentials

account_sid = os.getenv("TWILIO_SID")
auth_token = os.getenv("TWILIO_AUTH")

client = Client(account_sid, auth_token)

message = client.messages.create(
    body="🚨 Test Alert: ESP32-CAM Face Recognition SMS working!",
    from_="+13154966455",   # Twilio number
    to="+919703008779"      # Your mobile number
)

print("Message sent successfully!")