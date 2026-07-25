import sys
import os
# pyrefly: ignore [missing-import]
import cv2
import time

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from app.services.cctv_model_service import cctv_model_service
from app.services.violence_detection_service import violence_detection_service
from app.services.weapon_detection_service import weapon_detection_service

def test_models_on_video(video_path):
    print(f"Opening video: {video_path}")
    cap = cv2.VideoCapture(video_path)
    
    if not cap.isOpened():
        print("Error: Could not open video file.")
        return

    frame_count = 0
    start_time = time.time()
    
    # Process every N frames to speed things up
    process_interval = 10 
    
    try:
        while True:
            ret, frame = cap.read()
            if not ret:
                break
                
            frame_count += 1
            
            if frame_count % process_interval == 0:
                print(f"\n--- Processing Frame {frame_count} ---")
                
                # Convert frame to JPEG bytes to match the service interfaces
                is_success, buffer = cv2.imencode(".jpg", frame)
                if not is_success:
                    continue
                frame_bytes = buffer.tobytes()
                
                # 1. Run CCTV Model (Aggressive Poses)
                cctv_detected, cctv_conf = cctv_model_service.analyze_frame(frame_bytes)
                if cctv_detected:
                    print(f"⚠️  CCTV Model: Aggressive Pose Detected! (Confidence: {cctv_conf:.2f})")
                else:
                    print("✅ CCTV Model: Normal")
                
                # 2. Run Violence Model
                viol_detected, viol_conf, viol_class = violence_detection_service.analyze_frame(frame_bytes)
                if viol_detected:
                    print(f"⚠️  Violence Model: {viol_class} Detected! (Confidence: {viol_conf:.2f})")
                else:
                    print("✅ Violence Model: Normal")
                    
                # 3. Run Weapon Model
                weap_detected, weap_conf, weap_type = weapon_detection_service.analyze_frame(frame_bytes)
                if weap_detected:
                    print(f"⚠️  Weapon Model: {weap_type} Detected! (Confidence: {weap_conf:.2f})")
                else:
                    print("✅ Weapon Model: Clear")

    except KeyboardInterrupt:
        print("\nProcessing stopped by user.")
    
    cap.release()
    print(f"\nFinished processing in {time.time() - start_time:.2f} seconds.")

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python inference/cctv.py <path_to_video>")
        sys.exit(1)
        
    video_path = sys.argv[1]
    test_models_on_video(video_path)
