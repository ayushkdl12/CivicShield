from ultralytics import YOLO

# Load YOLO once
model = YOLO("yolov8n.pt")


def detect_people(frame):
    """
    Returns:
        person_found (bool)
        boxes (list)
    """

    results = model(frame, verbose=False)

    person_boxes = []

    for box in results[0].boxes:

        cls = int(box.cls[0])

        # COCO class 0 = person
        if cls == 0:
            person_boxes.append(box.xyxy[0].cpu().numpy())

    return len(person_boxes) > 0, person_boxes