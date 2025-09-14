import cv2
import os

# Load the pre-trained face detector
face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')

# Ask for person's name
person_name = input("Enter the person's name: ").strip()

# Create directory to save images
dataset_path = os.path.join("dataset", person_name)
os.makedirs(dataset_path, exist_ok=True)

# Initialize webcam
cap = cv2.VideoCapture(0)
count = 0
total_images = 100

print("[INFO] Starting face capture. Look at the camera...")

while True:
    ret, frame = cap.read()
    if not ret:
        print("[ERROR] Failed to access camera.")
        break

    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

    # Detect faces
    faces = face_cascade.detectMultiScale(gray, scaleFactor=1.3, minNeighbors=5)

    for (x, y, w, h) in faces:
        count += 1
        face_img = frame[y:y+h, x:x+w]

        # Save the captured face image
        img_path = os.path.join(dataset_path, f"{count}.png")
        cv2.imwrite(img_path, face_img)

        # Draw rectangle around face
        cv2.rectangle(frame, (x, y), (x+w, y+h), (255, 0, 0), 2)
        cv2.putText(frame, f"Image {count}/{total_images}", (10, 30),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 0), 2)

    cv2.imshow("Capturing Faces", frame)

    # Exit if 'q' is pressed or 100 images are taken
    if cv2.waitKey(1) & 0xFF == ord('q') or count >= total_images:
        break

cap.release()
cv2.destroyAllWindows()

print(f"[INFO] Collected {count} images of {person_name} in '{dataset_path}'")

