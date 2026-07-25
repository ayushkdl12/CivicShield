import cv2
from models.load_model import load_weapon_model

model = load_weapon_model()
frame = cv2.imread("test.jpg") # need a dummy frame
if frame is None:
    import numpy as np
    frame = np.zeros((480, 640, 3), dtype=np.uint8)

res = model(frame)
print(type(res))
print(type(res[0]))
