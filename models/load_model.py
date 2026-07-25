import os
from ultralytics import YOLO

def _resolve_model_path(filename: str) -> str:
    # 1. Check same directory as this script
    local_path = os.path.join(os.path.dirname(__file__), filename)
    if os.path.exists(local_path):
        return local_path
    # 2. Check backend/models directory
    backend_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "../backend/models", filename))
    if os.path.exists(backend_path):
        return backend_path
    return local_path

def load_cctv_model():
    model_path = _resolve_model_path("best.pt")
    return YOLO(model_path)

def load_violence_model():
    model_path = _resolve_model_path("violence_model.pt")
    return YOLO(model_path)

def load_weapon_model():
    model_path = _resolve_model_path("yolo11n.pt")
    return YOLO(model_path)

if __name__ == "__main__":
    print("Testing model loading...")
    
    print("1. Loading CCTV Model...")
    try:
        cctv_model = load_cctv_model()
        print("CCTV Model loaded successfully!")
    except Exception as e:
        print(f"Failed to load CCTV Model: {e}")
        
    print("\n2. Loading Violence Model...")
    try:
        violence_model = load_violence_model()
        print("Violence Model loaded successfully!")
    except Exception as e:
        print(f"Failed to load Violence Model: {e}")
        
    print("\n3. Loading Weapon Model...")
    try:
        weapon_model = load_weapon_model()
        print("Weapon Model loaded successfully!")
    except Exception as e:
        print(f"Failed to load Weapon Model: {e}")
