from ultralytics import YOLO
import cv2

# Load YOLOv8 Nano model (downloads automatically the first time)
model = YOLO("yolov8n.pt")

cap = cv2.VideoCapture(0)

while True:

    ret, frame = cap.read()

    if not ret:
        break

    # Run detection
    results = model(frame, verbose=False)

    # Draw detections
    annotated = results[0].plot()

    cv2.imshow("YOLO Test", annotated)

    if cv2.waitKey(1) & 0xFF == ord("q"):
        break

cap.release()
cv2.destroyAllWindows()