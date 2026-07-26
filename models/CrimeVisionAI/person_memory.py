from collections import defaultdict
from PIL import Image

# Store the last 8 frames for every tracked person
person_frames = defaultdict(list)


def update_person_frames(person_id, frame, box):
    """
    Saves cropped images for each tracked person.

    Returns:
        list of 8 PIL images when ready,
        otherwise None.
    """

    x1, y1, x2, y2 = box

    h, w = frame.shape[:2]

    x1 = max(0, x1)
    y1 = max(0, y1)
    x2 = min(w, x2)
    y2 = min(h, y2)

    crop = frame[y1:y2, x1:x2]

    if crop.size == 0:
        return None

    crop = Image.fromarray(crop[:, :, ::-1])  # BGR → RGB

    person_frames[person_id].append(crop)

    if len(person_frames[person_id]) > 8:
        person_frames[person_id].pop(0)

    if len(person_frames[person_id]) == 8:
        return person_frames[person_id].copy()

    return None