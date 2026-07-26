import cv2

from person_tracker import track_people
from person_memory import update_person_frames

from prediction_manager import (
    prediction_queue,
    predictions,
)

cap = cv2.VideoCapture(0)

while True:

    ret, frame = cap.read()

    if not ret:
        break

    people = track_people(frame)

    for person in people:

        pid = person["id"]

        x1, y1, x2, y2 = person["box"]

        frames = update_person_frames(
            pid,
            frame,
            person["box"]
        )

        if frames is not None and prediction_queue.empty():

            prediction_queue.put(
                (
                    pid,
                    frames
                )
            )

        if pid in predictions:

            label, score = predictions[pid]

            cv2.putText(
                frame,
                f"{label} {score:.1f}%",
                (x1, y1 - 15),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.7,
                (0,0,255),
                2
            )

        cv2.rectangle(
            frame,
            (x1,y1),
            (x2,y2),
            (0,255,0),
            2
        )

    cv2.imshow("CrimeVisionAI", frame)

    if cv2.waitKey(1)==ord("q"):
        break

prediction_queue.put(None)

cap.release()
cv2.destroyAllWindows()