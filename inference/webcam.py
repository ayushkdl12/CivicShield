import sys
import os
import time

# pyrefly: ignore [missing-import]
import cv2

# Ensure project root is on sys.path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from models.load_model import load_cctv_model, load_violence_model, load_weapon_model
from utils.preprocess import draw_alerts


def _try_load_anpr():
    """Attempt to load ANPR detector; returns None if unavailable."""
    try:
        from numberplate.anpr_detector import NepaliANPRDetector, plate_to_nepali_script
        detector = NepaliANPRDetector(auto_load=True)
        if detector.models_loaded:
            print("✓ ANPR models loaded")
            return detector, plate_to_nepali_script
        else:
            print("⚠ ANPR models failed to load — number plate detection disabled")
            return None, None
    except Exception as e:
        print(f"⚠ ANPR not available: {e}")
        return None, None


def run_webcam(source=0):
    """
    Real-time multi-model detection from webcam or video file.

    Models used (all degrade gracefully if weights are missing):
      1. Weapon detection (YOLO) — bounding boxes drawn on frame
      2. Violence detection (YOLO) — text overlay
      3. Aggressive pose / CCTV (YOLO) — text overlay
      4. Nepali ANPR number plate — text overlay with Devanagari script

    Controls:
      q — quit
    """
    print("=" * 60)
    print("  Alert360 — Real-Time Detection")
    print("=" * 60)

    # ── Load models ──────────────────────────────────────────────
    print("\nLoading models...")
    cctv_model = load_cctv_model()
    viol_model = load_violence_model()
    weap_model = load_weapon_model()
    anpr_detector, plate_to_nepali = _try_load_anpr()
    print()

    # ── Open video source ────────────────────────────────────────
    cap = cv2.VideoCapture(source)
    if not cap.isOpened():
        print(f"Error: cannot open video source '{source}'")
        return

    # Try to get native resolution / fps
    frame_w = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    frame_h = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    fps = cap.get(cv2.CAP_PROP_FPS) or 30
    print(f"Source: {source}  |  {frame_w}x{frame_h} @ {fps:.0f} FPS")
    print("Press 'q' to quit.\n")

    frame_count = 0
    fps_timer = time.time()
    display_fps = 0.0

    # ANPR runs less frequently to save CPU
    anpr_interval = 15  # run every N frames
    last_plate_text = ""
    last_plate_nepali = ""

    while True:
        ret, frame = cap.read()
        if not ret:
            # If video file, loop back
            if source != 0:
                cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
                continue
            break

        frame_count += 1

        # ── 1. Weapon detection (draw bounding boxes) ────────────
        try:
            weap_results = weap_model(frame, verbose=False)
            annotated_frame = weap_results[0].plot()  # type: ignore
        except Exception:
            annotated_frame = frame.copy()

        # ── 2. Violence detection ────────────────────────────────
        viol_detected = False
        try:
            viol_results = viol_model(frame, verbose=False)
            viol_detected = any(
                box.conf[0] > 0.5
                for result in viol_results
                for box in (result.boxes if result.boxes else [])
            )
        except Exception:
            pass

        # ── 3. Aggressive pose (CCTV) detection ──────────────────
        cctv_detected = False
        try:
            cctv_results = cctv_model(frame, verbose=False)
            cctv_detected = any(
                box.conf[0] > 0.5
                for result in cctv_results
                for box in (result.boxes if result.boxes else [])
            )
        except Exception:
            pass

        # ── 4. ANPR number plate (periodic) ──────────────────────
        if anpr_detector and frame_count % anpr_interval == 0:
            try:
                plate_text = anpr_detector.detect_number_plate(frame)
                if plate_text and not plate_text.startswith("⚠"):
                    last_plate_text = plate_text
                    last_plate_nepali = plate_to_nepali(plate_text) if plate_to_nepali else ""
                else:
                    last_plate_text = ""
                    last_plate_nepali = ""
            except Exception:
                pass

        # ── Draw overlays ────────────────────────────────────────
        annotated_frame = draw_alerts(annotated_frame, viol_detected, cctv_detected)

        text_y = 130  # below violence/aggressive overlays
        if last_plate_text:
            cv2.putText(
                annotated_frame,
                f"PLATE: {last_plate_text}",
                (50, text_y),
                cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 0), 2,
            )
            text_y += 35
            if last_plate_nepali:
                cv2.putText(
                    annotated_frame,
                    f"NP: {last_plate_nepali}",
                    (50, text_y),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 255), 2,
                )
                text_y += 35

        # ── FPS counter ──────────────────────────────────────────
        elapsed = time.time() - fps_timer
        if elapsed >= 1.0:
            display_fps = frame_count / elapsed
            frame_count = 0
            fps_timer = time.time()
        cv2.putText(
            annotated_frame,
            f"FPS: {display_fps:.1f}",
            (frame_w - 180, 30),
            cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2,
        )

        # ── Show ─────────────────────────────────────────────────
        cv2.imshow('Alert360 - Live Feed', annotated_frame)

        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

    cap.release()
    cv2.destroyAllWindows()
    print("\nStream stopped.")


if __name__ == "__main__":
    # Accept optional argument: webcam index (int) or video file path
    if len(sys.argv) > 1:
        arg = sys.argv[1]
        try:
            source = int(arg)
        except ValueError:
            source = arg
    else:
        source = 0
    run_webcam(source)
