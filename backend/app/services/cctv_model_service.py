import io
import os
from PIL import Image

MODEL_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../models"))
PT_PATH = os.path.join(MODEL_DIR, "best.pt")
ONNX_PATH = os.path.join(MODEL_DIR, "best.onnx")

class CCTVModelService:
    def __init__(self):
        self.model = None
        self.model_path = None
        
        # Look for ONNX first (highly recommended for CPU deployment), then PyTorch weights
        if os.path.exists(ONNX_PATH):
            self.model_path = ONNX_PATH
        elif os.path.exists(PT_PATH):
            self.model_path = PT_PATH

        if self.model_path:
            try:
                from ultralytics import YOLO
                self.model = YOLO(self.model_path)
                print(f"Loaded YOLO model from {self.model_path}")
            except ImportError:
                print("Warning: 'ultralytics' library is not installed. CCTV model running in MOCK mode.")
            except Exception as e:
                print(f"Error loading YOLO model from {self.model_path}: {e}. CCTV model running in MOCK mode.")
        else:
            print(f"Warning: No weights found at {PT_PATH} or {ONNX_PATH}. CCTV model running in MOCK mode.")

    def analyze_frame(self, image_bytes: bytes) -> tuple[bool, float]:
        """
        Analyzes a CCTV video frame (as bytes) to detect aggressive poses.
        
        Returns:
            (detected: bool, confidence: float)
        """
        if self.model is None:
            # Mock mode: check if bytes contain 'aggressive' or 'normal' text triggers
            # to make integration testing easy without weight files.
            try:
                content = image_bytes.decode('utf-8', errors='ignore')
                if 'aggressive' in content:
                    return True, 0.92
                elif 'normal' in content:
                    return False, 0.0
            except Exception:
                pass
            
            # Default mock behavior based on size of bytes to maintain deterministic responses
            is_aggressive = len(image_bytes) % 2 == 0
            conf = 0.88 if is_aggressive else 0.15
            return is_aggressive, conf

        try:
            # Read image bytes using PIL
            image = Image.open(io.BytesIO(image_bytes))
            
            # Run prediction with verbosity turned off
            results = self.model.predict(image, verbose=False)
            
            if not results:
                return False, 0.0
                
            # Since the model is trained with class 0: person for aggressive poses,
            # any high-confidence detection of 'person' counts as an aggressive pose.
            max_conf = 0.0
            detected = False
            
            for result in results:
                if hasattr(result, 'boxes') and result.boxes:
                    for box in result.boxes:
                        conf = float(box.conf[0])
                        if conf > max_conf:
                            max_conf = conf
                            detected = True
                            
            return detected, max_conf
            
        except Exception as e:
            print(f"Error during CCTV model inference: {e}")
            return False, 0.0

cctv_model_service = CCTVModelService()
