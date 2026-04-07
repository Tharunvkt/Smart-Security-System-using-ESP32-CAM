import cv2
import os
import numpy as np

# ================= ESP32-CAM STREAM =================
# ⚠️ This MUST be the MJPEG stream URL
stream_url = "http://10.170.191.168:81/stream"

# ================= FILE PATHS =================
model_path = "face_model.yml"
cascade_path = cv2.data.haarcascades + "haarcascade_frontalface_default.xml"

# ================= LOAD FACE CASCADE =================
face_cascade = cv2.CascadeClassifier(cascade_path)

# ================= LOAD TRAINED MODEL =================
if not os.path.exists(model_path):
    print("❌ face_model.yml not found. Train the model first!")
    exit()

recognizer = cv2.face.LBPHFaceRecognizer_create()
recognizer.read(model_path)
print("✅ Face recognition model loaded")

# ================= OPEN VIDEO STREAM =================
cap = cv2.VideoCapture(stream_url, cv2.CAP_FFMPEG)

if not cap.isOpened():
    print("❌ Cannot open ESP32-CAM stream")
    exit()

print("✅ ESP32-CAM stream opened")

# ================= MAIN LOOP =================
while True:
    ret, frame = cap.read()

    if not ret:
        print("⚠️ Failed to grab frame")
        continue

    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

    faces = face_cascade.detectMultiScale(
        gray,
        scaleFactor=1.2,
        minNeighbors=5,
        minSize=(80, 80)
    )

    for (x, y, w, h) in faces:
        face_roi = gray[y:y+h, x:x+w]

        label, confidence = recognizer.predict(face_roi)

        # 🔧 Confidence tuning
        if confidence < 70:
            name = "AUTHORIZED"
            color = (0, 255, 0)  # Green
        else:
            name = "UNAUTHORIZED"
            color = (0, 0, 255)  # Red

        cv2.rectangle(frame, (x, y), (x+w, y+h), color, 2)
        cv2.putText(
            frame,
            f"{name} ({int(confidence)})",
            (x, y - 10),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.8,
            color,
            2
        )

    cv2.imshow("ESP32-CAM Face Recognition", frame)

    # 🔴 Press Q to exit
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

# ================= CLEANUP =================
cap.release()
cv2.destroyAllWindows()
print("👋 Program exited safely")