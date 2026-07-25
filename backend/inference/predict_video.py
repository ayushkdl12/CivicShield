import sys
import os
import cv2
import imageio

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from models.load_model import load_cctv_model, load_violence_model, load_weapon_model
from utils.preprocess import draw_alerts

def visualize_video(input_path, output_path):
    print(f"Loading models...")
    # Load the real models
    cctv_model = load_cctv_model()
    viol_model = load_violence_model()
    weap_model = load_weapon_model()
    
    cap = cv2.VideoCapture(input_path)
    if not cap.isOpened():
        print(f"Error opening {input_path}")
        return

    fps = cap.get(cv2.CAP_PROP_FPS)
    if fps == 0 or fps != fps:
        fps = 10.0

    print(f"Processing video {input_path}...")
    
    # Use imageio to write standard H.264 video which plays natively on Mac
    writer = imageio.get_writer(output_path, fps=fps, codec='libx264', macro_block_size=None)
    
    frame_count = 0

    while True:
        ret, frame = cap.read()
        if not ret:
            break

        frame_count += 1
        
        # Draw results from weapon model
        weap_results = weap_model(frame, verbose=False)
        # pyrefly: ignore [bad-index]
        annotated_frame = weap_results[0].plot()  # type: ignore

        # Write text for the other models
        viol_results = viol_model(frame, verbose=False)
        cctv_results = cctv_model(frame, verbose=False)

        viol_detected = any(box.conf[0] > 0.5 for result in viol_results for box in (result.boxes if result.boxes else []))
        cctv_detected = any(box.conf[0] > 0.5 for result in cctv_results for box in (result.boxes if result.boxes else []))

        annotated_frame = draw_alerts(annotated_frame, viol_detected, cctv_detected)
            
        # OpenCV uses BGR, imageio expects RGB
        rgb_frame = cv2.cvtColor(annotated_frame, cv2.COLOR_BGR2RGB)
        writer.append_data(rgb_frame)
        
        if frame_count % 30 == 0:
            print(f"Processed {frame_count} frames...")

    cap.release()
    writer.close()
    print(f"Done! Annotated video saved to {output_path}")

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python visualize_video.py <input_video>")
    else:
        visualize_video(sys.argv[1], "annotated_output.mp4")
