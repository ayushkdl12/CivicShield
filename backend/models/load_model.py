import os
from ultralytics import YOLO

def load_cctv_model():
    model_path = os.path.join(os.path.dirname(__file__), "best.pt")
    return YOLO(model_path)

def load_violence_model():
    model_path = os.path.join(os.path.dirname(__file__), "violence_model.pt")
    return YOLO(model_path)

def load_weapon_model():
    model_path = os.path.join(os.path.dirname(__file__), "yolo11n.pt")
    return YOLO(model_path)
