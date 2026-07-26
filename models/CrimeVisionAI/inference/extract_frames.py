import cv2
import os

VIDEO_PATH = r"D:\CrimeVisionAI\data\test.avi"
OUTPUT_DIR = r"D:\CrimeVisionAI\outputs"

os.makedirs(OUTPUT_DIR, exist_ok=True)

cap = cv2.VideoCapture(VIDEO_PATH)

if not cap.isOpened():
    print("Cannot open video.")
    exit()

frame_count = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))

print("Total Frames:", frame_count)

# Extract 8 evenly spaced frames
indices = [
    int(i * frame_count / 8)
    for i in range(8)
]

current = 0
saved = 0

while True:

    ret, frame = cap.read()

    if not ret:
        break

    if current in indices:

        filename = os.path.join(
            OUTPUT_DIR,
            f"frame_{saved}.jpg"
        )

        cv2.imwrite(filename, frame)

        print("Saved:", filename)

        saved += 1

    current += 1

cap.release()

print("Done.")