import os
# pyrefly: ignore [missing-import]
import cv2
import re
# pyrefly: ignore [missing-import]
import numpy as np
from datetime import datetime
from threading import Thread

# ─────────────────────────────────────────────────────────────────────────────
# Nepali script conversion
# ─────────────────────────────────────────────────────────────────────────────

_ZONE_TO_DEVANAGARI = {
    "BA":"बा",
    "BAGMATI":"बागमती",
    "CHA":"च",
    "GA":"ग",
    "GANDAKI":"गण्डकी",
    "HA":"ह",
    "JA":"ज",
    "JHA":"झ",
    "KA":"क",
    "KHA":"ख",
    "KO":"को",
    "LU":"लु",
    "LUMBINI":"लुम्बिनी",
    "MA":"म",
    "MADESH":"मधेश",
    "ME":"मे",
    "NA":"ना",
    "PA":"प",
    "PRA":"प्रा",
    "PRADESH":"प्रदेश",
    "RA":"रा",
    "SU":"सु",
    "VE":"वे",
    "YA":"या",
}

_DEVANAGARI_DIGITS = str.maketrans('0123456789', '०१२३४५६७८९')

def plate_to_nepali_script(plate: str) -> str:
    if not plate or plate.startswith("⚠"):
        return plate
    parts = plate.strip().split()
    out   = []
    for p in parts:
        up = p.upper()
        if up in _ZONE_TO_DEVANAGARI:
            out.append(_ZONE_TO_DEVANAGARI[up])
        elif p.isdigit():
            out.append(p.translate(_DEVANAGARI_DIGITS))
        else:
            converted = ""
            for ch in p:
                if ch.isdigit():
                    converted += ch.translate(_DEVANAGARI_DIGITS)
                else:
                    converted += ch
            out.append(converted)
    return "  ".join(out)


# ─────────────────────────────────────────────────────────────────────────────
# ANPR Detector Class
# ─────────────────────────────────────────────────────────────────────────────

class NepaliANPRDetector:
    def __init__(self, auto_load=True):
        self.plate_detection_model = None
        self.text_extraction_model = None
        self.models_loaded = False
        if auto_load:
            self.load_models()

    def load_models(self):
        try:
            from ultralytics import YOLO
            from huggingface_hub import hf_hub_download
            repo_id = "workwithPujan/detect_plate.pt"
            print("Downloading/Loading Models from HuggingFace...")
            plate_path = hf_hub_download(repo_id=repo_id, filename="detect_plate.pt")
            text_path = hf_hub_download(repo_id=repo_id, filename="robo_best.pt")
            self.plate_detection_model = YOLO(plate_path)
            self.text_extraction_model = YOLO(text_path)
            self.models_loaded = True
            print("✓ Both models loaded successfully")
        except Exception as e:
            print(f"⚠ Models not loaded: {e}")
            self.plate_detection_model = None
            self.text_extraction_model = None
            self.models_loaded = False

    def guess_vehicle_type(self, frame) -> str:
        if not self.models_loaded or not self.plate_detection_model:
            return '2W'
        try:
            h, w = frame.shape[:2]
            frame_area = h * w
            res = self.plate_detection_model(frame, verbose=False)
            if not res or len(res[0].boxes) == 0:
                return '2W'
            best_area = 0
            best_ar   = 1.0
            for box in res[0].boxes:
                x1, y1, x2, y2 = map(int, box.xyxy[0])
                bw = x2 - x1
                bh = y2 - y1
                area = bw * bh
                if area > best_area:
                    best_area = area
                    best_ar   = bw / max(bh, 1)
            rel_area = best_area / max(frame_area, 1)
            if best_ar > 3.5 or rel_area > 0.012:
                return '4W'
            return '2W'
        except Exception:
            return '2W'

    def _upscale_if_needed(self, img, min_w=200, min_h=60):
        h, w = img.shape[:2]
        scale = max(min_w/max(w,1), min_h/max(h,1), 1.0)
        if scale > 1.0: 
            img = cv2.resize(img, None, fx=scale, fy=scale, interpolation=cv2.INTER_CUBIC)
        return img

    def _deskew_plate(self, gray):
        edges = cv2.Canny(gray, 50, 150, apertureSize=3)
        lines = cv2.HoughLinesP(edges, 1, np.pi/180, 60, minLineLength=gray.shape[1]//4, maxLineGap=10)
        if lines is None: return gray
        angles = []
        for line in lines:
            x1, y1, x2, y2 = line[0]
            if x2 != x1: angles.append(np.degrees(np.arctan2(y2-y1, x2-x1)))
        if not angles: return gray
        med = float(np.median(angles))
        if abs(med) > 15: return gray
        h, w = gray.shape[:2]
        M = cv2.getRotationMatrix2D((w/2, h/2), med, 1.0)
        return cv2.warpAffine(gray, M, (w, h), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)

    def _enhance_contrast(self, gray):
        return cv2.createCLAHE(clipLimit=3.0, tileGridSize=(4,4)).apply(gray)

    def crop_plate_region(self, frame):
        if not self.models_loaded or not self.plate_detection_model:
            return None, 0.0
        h, w = frame.shape[:2]
        best_crop, best_conf = None, 0.0
        for scale in [1.0, 1.5, 0.75]:
            fw = int(w * scale); fh = int(h * scale)
            probe = cv2.resize(frame, (fw, fh), interpolation=cv2.INTER_LINEAR) if scale != 1.0 else frame
            res = self.plate_detection_model(probe, verbose=False)
            if not res or len(res[0].boxes) == 0: continue
            for box in res[0].boxes:
                conf = float(box.conf[0])
                if conf <= best_conf: continue
                x1, y1, x2, y2 = map(int, box.xyxy[0])
                x1 = int(x1/scale); y1 = int(y1/scale); x2 = int(x2/scale); y2 = int(y2/scale)
                pad = 12; x1 = max(0, x1-pad); y1 = max(0, y1-pad); x2 = min(w, x2+pad); y2 = min(h, y2+pad)
                crop = frame[y1:y2, x1:x2]
                if crop.size > 0: best_crop, best_conf = crop, conf
        return best_crop, best_conf

    def preprocess_plate(self, plate_bgr):
        plate_bgr = self._upscale_if_needed(plate_bgr)
        gray = cv2.cvtColor(plate_bgr, cv2.COLOR_BGR2GRAY)
        gray = self._deskew_plate(gray)
        gray = self._enhance_contrast(gray)
        gray = cv2.resize(gray, None, fx=2, fy=2, interpolation=cv2.INTER_CUBIC)
        gray = cv2.bilateralFilter(gray, 9, 75, 75)
        blurred = cv2.GaussianBlur(gray, (0,0), 3)
        gray = cv2.addWeighted(gray, 1.8, blurred, -0.8, 0)
        gray = np.clip(gray, 0, 255).astype(np.uint8)
        return cv2.cvtColor(gray, cv2.COLOR_GRAY2BGR)

    def _preprocess_binarised(self, plate_bgr):
        plate_bgr = self._upscale_if_needed(plate_bgr)
        gray = cv2.cvtColor(plate_bgr, cv2.COLOR_BGR2GRAY)
        gray = self._deskew_plate(gray)
        gray = self._enhance_contrast(gray)
        gray = cv2.resize(gray, None, fx=2, fy=2, interpolation=cv2.INTER_CUBIC)
        gray = cv2.bilateralFilter(gray, 9, 75, 75)
        _, binary = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
        return cv2.cvtColor(binary, cv2.COLOR_GRAY2BGR)

    def _preprocess_red_plate(self, plate_bgr):
        plate_bgr = self._upscale_if_needed(plate_bgr, min_w=240, min_h=70)
        b, g, r = cv2.split(plate_bgr)
        gray = np.clip(g.astype(np.int32)*140//100 + b.astype(np.int32)*140//100 - r.astype(np.int32)*80//100, 0, 255).astype(np.uint8)
        gray = self._deskew_plate(gray)
        gray = self._enhance_contrast(gray)
        gray = cv2.resize(gray, None, fx=2, fy=2, interpolation=cv2.INTER_CUBIC)
        gray = cv2.bilateralFilter(gray, 9, 75, 75)
        blurred = cv2.GaussianBlur(gray, (0,0), 3)
        gray = cv2.addWeighted(gray, 1.9, blurred, -0.9, 0)
        gray = np.clip(gray, 0, 255).astype(np.uint8)
        return cv2.cvtColor(gray, cv2.COLOR_GRAY2BGR)

    def _detect_plate_color(self, plate_bgr):
        hsv = cv2.cvtColor(plate_bgr, cv2.COLOR_BGR2HSV)
        m1 = cv2.inRange(hsv, np.array([0, 100, 80]), np.array([10, 255, 255]))
        m2 = cv2.inRange(hsv, np.array([160, 100, 80]), np.array([180, 255, 255]))
        if cv2.countNonZero(m1 | m2) / (plate_bgr.shape[0]*plate_bgr.shape[1]) > 0.15: return 'red'
        wm = cv2.inRange(hsv, np.array([0, 0, 180]), np.array([180, 60, 255]))
        if cv2.countNonZero(wm) / (plate_bgr.shape[0]*plate_bgr.shape[1]) > 0.30: return 'white'
        return 'unknown'

    def extract_plate_text(self, preprocessed_img):
        if not self.models_loaded or not self.text_extraction_model:
            return ""
        res = self.text_extraction_model(preprocessed_img, verbose=False)
        if not res or len(res[0].boxes) == 0: return ""
        r = res[0]
        chars = []
        for box in r.boxes:
            x1, y1, x2, y2 = box.xyxy[0].tolist()
            chars.append({"x": (x1+x2)/2, "y": (y1+y2)/2, "y1": y1, "y2": y2, "h": y2-y1,
                           "label": r.names[int(box.cls[0])], "conf": float(box.conf[0])})
        chars = [c for c in chars if c["conf"] >= 0.18]
        if not chars: return ""

        def _iou(a, b):
            ix1 = max(a['x'] - a['h']*0.5, b['x'] - b['h']*0.5)
            ix2 = min(a['x'] + a['h']*0.5, b['x'] + b['h']*0.5)
            iy1 = max(a['y1'], b['y1'])
            iy2 = min(a['y2'], b['y2'])
            inter = max(0, ix2-ix1) * max(0, iy2-iy1)
            union = a['h']**2 + b['h']**2 - inter
            return inter/union if union > 0 else 0.0

        chars.sort(key=lambda c: c['conf'], reverse=True)
        kept = []
        for c in chars:
            if all(_iou(c, k) < 0.6 for k in kept): kept.append(c)
        chars = kept
        chars.sort(key=lambda c: c["y"])

        def overlap(c, row):
            ry1 = min(rc["y1"] for rc in row)
            ry2 = max(rc["y2"] for rc in row)
            ov = max(0.0, min(c["y2"], ry2) - max(c["y1"], ry1))
            sh = min(c["h"], ry2-ry1)
            return ov/sh if sh > 0 else 0.0

        rows = []
        for ch in chars:
            best_r, best_v = None, 0.0
            for row in rows:
                v = overlap(ch, row)
                if v > best_v: best_v, best_r = v, row
            if best_r and best_v >= 0.35: best_r.append(ch)
            else: rows.append([ch])
        rows.sort(key=lambda row: np.mean([c["y"] for c in row]))
        text = ""
        for row in rows:
            row.sort(key=lambda c: c["x"])
            text += "".join(c["label"] for c in row)
        return text

    def detect_number_plate(self, frame):
        try:
            if not self.models_loaded: return "⚠ Models not loaded"
            candidates = []
            crop, conf = self.crop_plate_region(frame)
            if crop is not None:
                plate_color = self._detect_plate_color(crop)
                preprocessors = [
                    (self.preprocess_plate, "enhanced", 1.0),
                    (self._preprocess_binarised, "binary", 1.0),
                    (self._preprocess_red_plate, "red_ch", 1.2 if plate_color == 'red' else 0.8),
                ]
                def _inv(plate_bgr): return cv2.bitwise_not(self._preprocess_binarised(plate_bgr))
                preprocessors.append((_inv, "inv_binary", 0.9))  # type: ignore
                for fn, lbl, weight in preprocessors:
                    try:
                        text = self.extract_plate_text(fn(crop))
                        if text: candidates.append((text, conf*weight, lbl))
                    except Exception: pass
            
            fh, fw = frame.shape[:2]
            scale = min(1.0, 1280.0/max(fw, 1))
            probe = cv2.resize(frame, (int(fw*scale), int(fh*scale)), interpolation=cv2.INTER_LINEAR) if scale < 1.0 else frame
            for fn, lbl, w in [(self.preprocess_plate, "full_std", 0.5), (self._preprocess_red_plate, "full_red", 0.5)]:
                try:
                    text = self.extract_plate_text(fn(probe))
                    if text: candidates.append((text, 0.3*w, lbl))
                except Exception: pass
            
            if not candidates: return "⚠ No plate detected"

            def _score(text):
                tokens = re.findall(r'[A-Z]+|\d+', text.upper())
                score = 0
                for i, t in enumerate(tokens[:4]):
                    if i == 0 and t.isalpha() and len(t) == 2: score += 2
                    elif i == 1 and t.isdigit(): score += 2
                    elif i == 2 and t.isalpha(): score += 2
                    elif i == 3 and t.isdigit() and len(t) >= 2: score += 3
                    else: score += 1
                return score

            candidates.sort(key=lambda c: (_score(c[0]), len(c[0]), c[1]), reverse=True)
            best = candidates[0][0]
            return self.format_nepali_plate(best) if best else "⚠ No text found"
        except Exception as e:
            return f"⚠ {e}"

    def format_nepali_plate(self, text):
        NEPALI_DIGITS = str.maketrans('०१२३४५६७८९', '0123456789')
        OCR_FIXES = {'O': '0', 'I': '1', 'S': '5', 'Z': '2', 'Q': '0', 'B': '8'}
        SINGLE_TO_ZONE = {
            "K": "KA", "KH": "KHA", "G": "GA", "GH": "GHA", "C": "CHA", "CH": "CHA",
            "J": "JA", "JH": "JHA", "T": "TA", "TH": "THA", "D": "DA", "DH": "DHA",
            "N": "NA", "P": "PA", "PH": "PHA", "BH": "BHA", "M": "MA", "Y": "YA",
            "R": "RA", "L": "LA", "W": "WA", "V": "WA", "S": "SA", "SH": "SHA", "H": "HA",
            "KA": "KA", "KHA": "KHA", "GA": "GA", "GHA": "GHA", "CHA": "CHA", "JA": "JA",
            "JHA": "JHA", "TA": "TA", "THA": "THA", "DA": "DA", "DHA": "DHA", "NA": "NA",
            "PA": "PA", "PHA": "PHA", "BHA": "BHA", "MA": "MA", "YA": "YA", "RA": "RA",
            "LA": "LA", "WA": "WA", "SA": "SA", "SHA": "SHA", "HA": "HA",
        }
        text = text.translate(NEPALI_DIGITS)
        clean = text.replace(" ", "").upper()
        tokens = re.findall(r'[A-Z]+|\d+', clean)
        if not tokens: return clean

        def _fix(s):
            r = list(s)
            for i, ch in enumerate(r):
                if ch in OCR_FIXES:
                    ld = (i > 0 and r[i-1].isdigit())
                    rd = (i < len(r)-1 and r[i+1].isdigit())
                    if ld or rd: r[i] = OCR_FIXES[ch]
            return ''.join(r)

        clean = _fix(clean)
        tokens = re.findall(r'[A-Z]+|\d+', clean)
        district = series = zone = None
        pending = []
        for tok in tokens:
            if district is None: district = tok
            elif series is None and tok.isdigit(): series = tok
            elif zone is None and tok.isalpha(): zone = SINGLE_TO_ZONE.get(tok, tok)
            elif tok.isdigit(): pending.append(tok)
        number = "".join(pending) if pending else None
        parts = [p for p in [district, series, zone, number] if p]
        if len(parts) >= 3: return " ".join(parts)
        if len(clean) >= 9: return f"{clean[:2]} {clean[2:3]} {clean[3:6]} {clean[6:]}"
        if len(clean) >= 7: return f"{clean[:2]} {clean[2:3]} {clean[3:5]} {clean[5:]}"
        return clean
