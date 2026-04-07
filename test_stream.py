import cv2
import urllib.request
import numpy as np

url = "http://10.11.245.168/capture"
print("Starting ESP32-CAM capture loop...")

while True:
    try:
        resp = urllib.request.urlopen(url, timeout=5)
        print("Frame grabbed!")  # <-- debug
        image = np.asarray(bytearray(resp.read()), dtype=np.uint8)
        frame = cv2.imdecode(image, cv2.IMREAD_COLOR)
        print("Frame decoded!")  # <-- debug
    except Exception as e:
        print("Error grabbing frame:", e)
        continue

    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    print("Converted to grayscale.")  # <-- debug

    faces = cv2.CascadeClassifier("haarcascade_frontalface_default.xml").detectMultiScale(gray, 1.2, 5)
    print(f"Faces detected: {len(faces)}")  # <-- debug

    for (x, y, w, h) in faces:
        cv2.rectangle(frame, (x, y), (x+w, y+h), (0, 255, 0), 2)

    cv2.imshow("Frame", frame)

    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cv2.destroyAllWindows()
