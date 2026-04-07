import cv2
import os
import numpy as np

dataset_path = "dataset/person1"
model_save_path = "face_model.yml"

faces = []
labels = []

label = 1  # person1 label

for image_name in os.listdir(dataset_path):
    img_path = os.path.join(dataset_path, image_name)
    img = cv2.imread(img_path, cv2.IMREAD_GRAYSCALE)
    
    # Resize face to 200x200
    img = cv2.resize(img, (200, 200))
    
    faces.append(img)
    labels.append(label)

faces = np.array(faces)
labels = np.array(labels)

# Create LBPH recognizer
recognizer = cv2.face.LBPHFaceRecognizer_create()
recognizer.train(faces, labels)
recognizer.save(model_save_path)

print("✅ Model trained and saved as", model_save_path)
