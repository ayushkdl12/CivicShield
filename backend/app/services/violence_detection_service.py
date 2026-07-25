import io
import os
from PIL import Image

MODEL_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../models"))
PT_PATH = os.path.join(MODEL_DIR, "violence_model.pt")
ONNX_PATH = os.path.join(MODEL_DIR, "violence_model.onnx")

class ViolenceDetectionService:
    def __init__(self):
        self.model = None
        self.model_path = None
        
        if os.path.exists(ONNX_PATH):
            self.model_path = ONNX_PATH
        elif os.path.exists(PT_PATH):
            self.model_path = PT_PATH

        if self.model_path:
            try:
                from ultralytics import YOLO
                self.model = YOLO(self.model_path)
                print(f"Loaded YOLO violence detection model from {self.model_path}")
            except ImportError:
                print("Warning: 'ultralytics' library is not installed. Violence detection running in MOCK mode.")
            except Exception as e:
                print(f"Error loading YOLO model from {self.model_path}: {e}. Violence detection running in MOCK mode.")
        else:
            print(f"Warning: No weights found at {PT_PATH} or {ONNX_PATH}. Violence detection running in MOCK mode.")

    def analyze_frame(self, image_bytes: bytes) -> tuple[bool, float, str]:
        """
        Analyzes a CCTV video frame (as bytes) to detect violence.
        
        Returns:
            (detected: bool, confidence: float, class_name: str)
        """
        if self.model is None:
            # Mock mode: check if bytes contain 'violence' or 'nonviolence' text triggers
            # to make integration testing easy without weight files.
            try:
                content = image_bytes.decode('utf-8', errors='ignore')
                if 'violence' in content and 'nonviolence' not in content:
                    return True, 0.93, "Violence"
                elif 'nonviolence' in content:
                    return False, 0.99, "NonViolence"
            except Exception:
                pass
            
            # Default mock behavior based on size of bytes to maintain deterministic responses
            has_violence = len(image_bytes) % 2 != 0
            conf = 0.85 if has_violence else 0.92
            return has_violence, conf, "Violence" if has_violence else "NonViolence"

        try:
            # Read image bytes using PIL
            image = Image.open(io.BytesIO(image_bytes))
            
            # Run prediction with verbosity turned off
            results = self.model.predict(image, verbose=False)
            
            if not results:
                return False, 0.0, "NonViolence"
                
            max_conf = 0.0
            detected = False
            detected_class = "NonViolence"
            
            # The dataset has classes: ['NonViolence', 'Violence']
            # We look for the 'Violence' class with highest confidence.
            for result in results:
                if hasattr(result, 'boxes') and result.boxes:
                    for i, box in enumerate(result.boxes):
                        conf = float(box.conf[0])
                        cls_idx = int(box.cls[0])
                        class_name = result.names[cls_idx] if hasattr(result, 'names') else str(cls_idx)
                        
                        if class_name == 'Violence' and conf > max_conf:
                            max_conf = conf
                            detected = True
                            detected_class = class_name
                            
            return detected, max_conf, detected_class
            
        except Exception as e:
            print(f"Error during Violence detection inference: {e}")
            return False, 0.0, "NonViolence"

violence_detection_service = ViolenceDetectionService()
