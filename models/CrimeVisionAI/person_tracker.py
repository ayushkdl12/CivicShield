from ultralytics import YOLO

# Load YOLO only once
model = YOLO("yolov8n.pt")


def track_people(frame):
    """
    Returns:
        people = [
            {
                "id": track_id,
                "box": (x1, y1, x2, y2),
                "confidence": conf
            },
            ...
        ]
    """

    results = model.track(
        source=frame,
        persist=True,
        tracker="bytetrack.yaml",
        verbose=False
    )

    people = []

    if len(results) == 0:
        return people

    result = results[0]

    if result.boxes is None:
        return people

    for box in result.boxes:

        if box.id is None:
            continue

        cls = int(box.cls[0])

        # COCO class 0 = person
        if cls != 0:
            continue

        x1, y1, x2, y2 = map(int, box.xyxy[0])

        people.append({
            "id": int(box.id[0]),
            "box": (x1, y1, x2, y2),
            "confidence": float(box.conf[0])
        })

    return people