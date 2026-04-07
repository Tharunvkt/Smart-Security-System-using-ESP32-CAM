import cv2
import urllib.request
import numpy as np
import requests
from datetime import datetime
from twilio.rest import Client
import time

# ================= TWILIO CONFIG =================
ACCOUNT_SID = " "
AUTH_TOKEN  = " "
FROM_NUMBER = " "
TO_NUMBER   = ""

client = Client(ACCOUNT_SID, AUTH_TOKEN)

# ================= TELEGRAM CONFIG =================
BOT_TOKEN = "7990657219:AAFJ3aCc8C1ojviV4J9YeOQbI_rj9dhXXLE"
CHAT_ID   = "6174028965"
TELEGRAM_URL = f"https://api.telegram.org/bot{BOT_TOKEN}/sendPhoto"

# ================= ESP32-CAM =================
URL = "http://10.170.191.168/capture"

# ================= LOAD FACE MODEL =================
recognizer = cv2.face.LBPHFaceRecognizer_create()
recognizer.read("face_model.yml")

face_cascade = cv2.CascadeClassifier(
    "haarcascade_frontalface_default.xml"
)

print("✅ Face recognition + Twilio + Telegram started")

# ================= UNKNOWN COUNT =================
unknown_count = 0
last_unknown_time = 0
UNKNOWN_DELAY = 10   # seconds (prevents repeated counting)

# ================= TELEGRAM FUNCTION =================
def send_telegram_image(image, timestamp, count):
    _, img_encoded = cv2.imencode(".jpg", image)

    caption = (
        "🚨 ALERT: Unknown Person Detected\n"
        f"🕒 Time: {timestamp}\n"
        f"👤 Unknown Count: {count}"
    )

    files = {
        "photo": ("intruder.jpg", img_encoded.tobytes())
    }

    data = {
        "chat_id": CHAT_ID,
        "caption": caption
    }

    requests.post(TELEGRAM_URL, files=files, data=data)

# ================= MAIN LOOP =================
while True:
    img_resp = urllib.request.urlopen(URL)
    img_np = np.array(bytearray(img_resp.read()), dtype=np.uint8)
    frame = cv2.imdecode(img_np, cv2.IMREAD_COLOR)

    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    faces = face_cascade.detectMultiScale(gray, 1.3, 5)

    current_time = datetime.now().strftime("%d-%m-%Y  %H:%M:%S")
    now = time.time()

    # Show timestamp
    cv2.putText(
        frame,
        current_time,
        (10, frame.shape[0] - 10),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.6,
        (255, 255, 255),
        2
    )

    for (x, y, w, h) in faces:
        face_img = gray[y:y+h, x:x+w]
        label, confidence = recognizer.predict(face_img)

        # ============ AUTHORIZED ============
        if confidence < 60:
            name = "AUTHORIZED"
            color = (0, 255, 0)

        # ============ UNKNOWN ============
        else:
            name = "UNKNOWN"
            color = (0, 0, 255)

            # Count unknown only once per delay
            if now - last_unknown_time > UNKNOWN_DELAY:
                unknown_count += 1
                last_unknown_time = now

                # 📸 Telegram alert
                send_telegram_image(frame, current_time, unknown_count)
                print("📸 Telegram alert sent")

                # 📩 SMS alert
                client.messages.create(
                    body=(
                        "🚨 ALERT!\n"
                        "Unknown person detected.\n"
                        f"Time: {current_time}\n"
                        f"Unknown Count: {unknown_count}"
                    ),
                    from_=FROM_NUMBER,
                    to=TO_NUMBER
                )
                print("📩 SMS alert sent")

        cv2.rectangle(frame, (x, y), (x+w, y+h), color, 2)
        cv2.putText(
            frame,
            f"{name} ({int(confidence)})",
            (x, y-10),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.7,
            color,
            2
        )

    # ===== DISPLAY UNKNOWN COUNT ON SCREEN =====
    cv2.putText(
        frame,
        f"Unknown Count: {unknown_count}",
        (10, 30),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.9,
        (0, 0, 255),
        2
    )

    cv2.imshow("ESP32-CAM Security System", frame)

    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cv2.destroyAllWindows()