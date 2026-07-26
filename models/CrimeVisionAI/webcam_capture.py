import cv2
from PIL import Image
from inference import predict_ours

# Open webcam
cap = cv2.VideoCapture(0)

frames = []

print("===================================")
print(" CrimeVisionAI - Webcam Detection")
print("===================================")
print("Press SPACE to capture a frame")
print("Need 8 frames")
print("Press Q to quit\n")

while True:

    ret, frame = cap.read()

    if not ret:
        break

    cv2.imshow("CrimeVisionAI", frame)

    key = cv2.waitKey(1)

    # SPACE BAR
    if key == ord(" "):

        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

        pil = Image.fromarray(rgb)

        # Save frame
        frames.append(pil)

        print(f"Captured {len(frames)}/8")

        # When 8 frames are collected
        if len(frames) == 8:

            print("\nRunning AI prediction...\n")

            result = predict_ours(frames)

            print("Top Predictions\n")

            for i in range(3):
                label = result["top3_labels"][i]
                score = result["top3_scores"][i] * 100

                print(f"{i+1}. {label:15} {score:.2f}%")

            print("\nDone!")

            frames.clear()

            print("\nYou can capture another 8 frames.")

    # Quit
    elif key == ord("q"):
        break

cap.release()
cv2.destroyAllWindows()