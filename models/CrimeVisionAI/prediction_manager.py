from queue import Queue
import threading

from inference import predict_ours

prediction_queue = Queue()

predictions = {}


def ai_worker():

    while True:

        item = prediction_queue.get()

        if item is None:
            break

        person_id, frames = item

        try:

            result = predict_ours(frames)

            predictions[person_id] = (
                result["top3_labels"][0],
                result["top3_scores"][0] * 100
            )

        except Exception as e:

            print(e)


thread = threading.Thread(
    target=ai_worker,
    daemon=True
)

thread.start()