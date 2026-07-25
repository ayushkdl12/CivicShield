import cv2

def draw_alerts(frame, viol_detected, cctv_detected):
    from utils.labels import VIOLENCE_LABEL, AGGRESSIVE_POSE_LABEL, COLOR_VIOLENCE, COLOR_AGGRESSIVE
    
    annotated = frame.copy()
    text_y = 50
    if viol_detected:
        cv2.putText(annotated, VIOLENCE_LABEL, (50, text_y), cv2.FONT_HERSHEY_SIMPLEX, 1, COLOR_VIOLENCE, 3)
        text_y += 40
    if cctv_detected:
        cv2.putText(annotated, AGGRESSIVE_POSE_LABEL, (50, text_y), cv2.FONT_HERSHEY_SIMPLEX, 1, COLOR_AGGRESSIVE, 3)
        
    return annotated
