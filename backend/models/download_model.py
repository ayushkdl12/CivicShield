import os
from huggingface_hub import hf_hub_download
from ultralytics import YOLO

def download_models():
    models_dir = os.path.abspath(os.path.dirname(__file__))
    os.makedirs(models_dir, exist_ok=True)
    
    print("1. Downloading Violence Detection Model...")
    try:
        viol_path = hf_hub_download(repo_id="siwon23/violence-detection-yolov8", filename="yolo_best.pt")
        os.system(f"cp {viol_path} {os.path.join(models_dir, 'violence_model.pt')}")
        print("✓ Violence model saved as violence_model.pt")
    except Exception as e:
        print(f"Error downloading violence model: {e}")

    print("2. Downloading Weapon Detection Model...")
    try:
        weap_path = hf_hub_download(repo_id="Hadi959/weapon-detection-yolov8", filename="best.pt")
        os.system(f"cp {weap_path} {os.path.join(models_dir, 'yolo11n.pt')}")
        print("✓ Weapon model saved as yolo11n.pt")
    except Exception as e:
        print(f"Error downloading weapon model: {e}")
        
    print("3. Downloading General Detection Model (for CCTV poses)...")
    try:
        # Standard yolov8n detects 'person' as class 0, which triggers the CCTV logic
        model = YOLO('yolov8n.pt') 
        os.system(f"cp yolov8n.pt {os.path.join(models_dir, 'best.pt')}")
        print("✓ CCTV model saved as best.pt")
    except Exception as e:
        print(f"Error downloading CCTV model: {e}")

if __name__ == "__main__":
    download_models()
