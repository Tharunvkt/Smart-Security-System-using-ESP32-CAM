import cv2
import urllib.request
import numpy as np
import requests
from datetime import datetime
from twilio.rest import Client

# ================= TWILIO CONFIG =================
ACCOUNT_SID = ""
AUTH_TOKEN  = ""
FROM_NUMBER = ""
TO_NUMBER   = ""

client = Client(ACCOUNT_SID, AUTH_TOKEN)

# ================= TELEGRAM CONFIG =================
BOT_TOKEN = "7990657219:AAFJ3aCc8C1ojviV4J9YeOQbI_rj9dhXXLE"
CHAT_ID   = "6174028965"
TELEGRAM_URL = f"https://api.telegram.org/bot{BOT_TOKEN}/sendPhoto"

# ================= ESP32-CAM =================
URL = "http://10.171.93.2/capture"

# ================= LOAD FACE MODEL =================
recognizer = cv2.face.LBPHFaceRecognizer_create()
recognizer.read("face_model.yml")

face_cascade = cv2.CascadeClassifier("haarcascade_frontalface_default.xml")

sms_sent = False  # prevents spam

print("✅ Face recognition + Twilio + Telegram started")

# ================= TELEGRAM FUNCTION =================
def send_telegram_image(image, caption):
    _, img_encoded = cv2.imencode(".jpg", image)
    files = {"photo": ("intruder.jpg", img_encoded.tobytes())}
    data = {"chat_id": CHAT_ID, "caption": caption}
    response = requests.post(TELEGRAM_URL, files=files, data=data)
    if response.status_code == 200:
        print("📸 Image sent to Telegram successfully")
    else:
        print("❌ Failed to send Telegram image:", response.text)

# ================= MAIN LOOP =================
while True:
    try:
        # Capture frame from ESP32-CAM
        img_resp = urllib.request.urlopen(URL)
        img_np = np.array(bytearray(img_resp.read()), dtype=np.uint8)
        frame = cv2.imdecode(img_np, cv2.IMREAD_COLOR)

        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        faces = face_cascade.detectMultiScale(gray, 1.3, 5)

        # Timestamp
        current_time = datetime.now().strftime("%d-%m-%Y %H:%M:%S")

        # Show timestamp on frame
        cv2.putText(frame, current_time, (10, frame.shape[0]-10),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)

        for (x, y, w, h) in faces:
            face_img = gray[y:y+h, x:x+w]
            label, confidence = recognizer.predict(face_img)

            if confidence < 60:
                name = "AUTHORIZED"
                color = (0, 255, 0)
                sms_sent = False  # reset alert
            else:
                name = "UNKNOWN"
                color = (0, 0, 255)

                if not sms_sent:
                    # Crop face from frame and resize for Telegram
                    face_crop = frame[y:y+h, x:x+w]
                    face_crop = cv2.resize(face_crop, (200, 200))

                    # Send cropped face to Telegram
                    caption = f"🚨 ALERT: Unknown Person\nConfidence: {int(confidence)}%\nTime: {current_time}"
                    send_telegram_image(face_crop, caption)

                    # Send SMS via Twilio
                    client.messages.create(
                        body=f"🚨 ALERT!\nUnknown person detected.\nConfidence: {int(confidence)}%\nTime: {current_time}",
                        from_=FROM_NUMBER,
                        to=TO_NUMBER
                    )
                    print("📩 Alert SMS sent")

                    sms_sent = True

            # Draw rectangle and label on frame
            cv2.rectangle(frame, (x, y), (x+w, y+h), color, 2)
            cv2.putText(frame, f"{name} ({int(confidence)})", (x, y-10),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.7, color, 2)

        cv2.imshow("ESP32-CAM Security System", frame)

        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

    except Exception as e:
        print("Error:", e)
        continue

cv2.destroyAllWindows()