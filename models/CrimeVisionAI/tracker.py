from ultralytics import YOLO

model = YOLO("yolov8n.pt")


def track_people(frame):

    results = model.track(
        frame,
        persist=True,
        classes=[0],
        verbose=False
    )

    boxes = []
    track_ids = []

    if len(results) == 0:
        return False, boxes, track_ids

    result = results[0]

    if result.boxes is None:
        return False, boxes, track_ids

    for box in result.boxes:

        if box.id is None:
            continue

        x1, y1, x2, y2 = box.xyxy[0].tolist()

        boxes.append([x1, y1, x2, y2])

        track_ids.append(int(box.id.item()))

    return len(boxes) > 0, boxes, track_ids