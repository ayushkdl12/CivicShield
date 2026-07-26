import httpx
import os
import time
import threading
from queue import Queue
from datetime import datetime

import cv2
from PIL import Image

from inference import predict_ours
from tracker import track_people
from database.event_logger import log_event

BACKEND_URL = os.getenv('CRIMEVISION_BACKEND_URL', 'http://localhost:8000')
INTERNAL_API_KEY = os.getenv('CRIMEVISION_INTERNAL_KEY', 'dev_internal_key')


def send_detection_to_backend(camera_id: str, zone_id: str, hazard_type: str, confidence: float, clip_url: str | None = None) -> None:
    try:
        with httpx.Client(timeout=5.0) as client:
            client.post(
                f"{BACKEND_URL}/internal/cctv/detections",
                headers={"x-internal-key": INTERNAL_API_KEY},
                json={
                    "camera_id": camera_id,
                    "zone_id": zone_id,
                    "hazard_type": hazard_type,
                    "confidence": confidence,
                    "detected_at": datetime.utcnow().isoformat(),
                    "clip_url": clip_url,
                },
            )
    except Exception as e:
        print(f"Failed to publish detection to backend: {e}")

# ---------------------------------
# Webcam
# ---------------------------------

cap = cv2.VideoCapture(0)

if not cap.isOpened():
    print("Cannot open webcam")
    exit()

# ---------------------------------
# Settings
# ---------------------------------

prediction = "Waiting..."
confidence = 0.0

frames = []
frame_queue = Queue(maxsize=1)

processing = False

last_alert_time = 0

ALERT_THRESHOLD = 7.0
ALERT_COOLDOWN = 10

os.makedirs("alerts", exist_ok=True)

# ---------------------------------
# AI Worker
# ---------------------------------

def ai_worker():

    global prediction
    global confidence
    global processing

    while True:

        data = frame_queue.get()

        if data is None:
            break

        try:

            result = predict_ours(data)

            prediction = result["top3_labels"][0]
            confidence = result["top3_scores"][0] * 100

            print(f"Prediction: {prediction} ({confidence:.2f}%)")

        except Exception as e:

            print("Prediction Error:", e)

        processing = False


thread = threading.Thread(target=ai_worker, daemon=True)
thread.start()

print("----------------------------------")
print(" CrimeVisionAI Live CCTV")
print("----------------------------------")
print("Press Q to Quit")

# ---------------------------------
# Main Loop
# ---------------------------------

while True:

    ret, frame = cap.read()

    if not ret:
        break

    person_found, boxes, track_ids = track_people(frame)

    # ----------------------------
    # Draw ByteTrack IDs
    # ----------------------------

    for box, track_id in zip(boxes, track_ids):

        x1, y1, x2, y2 = map(int, box)

        cv2.rectangle(
            frame,
            (x1, y1),
            (x2, y2),
            (0, 255, 0),
            2,
        )

        cv2.putText(
            frame,
            f"ID {track_id}",
            (x1, y1 - 10),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.6,
            (0, 255, 0),
            2,
        )

    # ----------------------------
    # Collect Frames
    # ----------------------------

    if person_found:

        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

        frames.append(Image.fromarray(rgb))

        if len(frames) > 8:
            frames.pop(0)

        if len(frames) == 8:

            if frame_queue.empty() and not processing:

                processing = True
                frame_queue.put(frames.copy())

    else:

        frames.clear()

    # ----------------------------
    # Alert Logic
    # ----------------------------

    current_time = time.time()

    if confidence < ALERT_THRESHOLD:

        text = f"Monitoring ({confidence:.1f}%)"
        color = (0, 255, 0)

    else:

        text = f"ALERT: {prediction} ({confidence:.1f}%)"
        color = (0, 0, 255)

        if current_time - last_alert_time > ALERT_COOLDOWN:

            filename = datetime.now().strftime("%Y%m%d_%H%M%S.jpg")

            image_path = os.path.join("alerts", filename)

            cv2.imwrite(image_path, frame)

            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

            person_id = track_ids[0] if len(track_ids) > 0 else -1

            log_event(
                timestamp,
                person_id,
                prediction,
                confidence,
                image_path
            )

            print("--------------------------------")
            print(" ALERT SAVED ")
            print("--------------------------------")
            print("Time       :", timestamp)
            print("Person ID  :", person_id)
            print("Crime      :", prediction)
            print("Confidence :", f"{confidence:.2f}%")
            print("Image      :", image_path)
            print("--------------------------------")

            last_alert_time = current_time

            send_detection_to_backend(
                camera_id=f"cam-{track_ids[0]}" if len(track_ids) > 0 else 'cam-unknown',
                zone_id='crimevision_live',
                hazard_type=prediction.lower().replace(' ', '_'),
                confidence=confidence / 100.0,
                clip_url=image_path,
            )

    # ----------------------------
    # Status
    # ----------------------------

    status = "Person Detected" if person_found else "No Person"

    cv2.putText(
        frame,
        text,
        (20, 40),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.8,
        color,
        2,
    )

    cv2.putText(
        frame,
        status,
        (20, 75),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.7,
        (255, 255, 0),
        2,
    )

    cv2.imshow("CrimeVisionAI Live", frame)

    key = cv2.waitKey(1) & 0xFF

    if key == ord("q"):
        break

# ---------------------------------
# Cleanup
# ---------------------------------

frame_queue.put(None)

thread.join()

cap.release()

cv2.destroyAllWindows()