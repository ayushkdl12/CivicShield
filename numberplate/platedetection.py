"""
Nepali Number Plate Scanner App
A dedicated, lightweight application focused ONLY on scanning license plates from images, videos, or live camera feeds.
"""

import os
import cv2
import time
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from PIL import Image, ImageTk
from threading import Thread


# pyrefly: ignore [missing-import]
from anpr_detector import NepaliANPRDetector, plate_to_nepali_script


# ─────────────────────────────────────────────────────────────────────────────
# UI Color Palette & Fonts
# ─────────────────────────────────────────────────────────────────────────────

C = {
    'bg0':     '#0b1528',
    'bg1':     '#112038',
    'bg2':     '#1d3050',
    'bg3':     '#2a4365',
    'accent':  '#3b82f6',
    'green':   '#10b981',
    'yellow':  '#f59e0b',
    'red':     '#ef4444',
    'txt0':    '#f8fafc',
    'txt1':    '#94a3b8',
    'border':  '#1e293b',
}

FONT_TITLE  = ('Segoe UI', 16, 'bold')
FONT_HEADER = ('Segoe UI', 12, 'bold')
FONT_BODY   = ('Segoe UI', 10)
FONT_PLATE  = ('Consolas', 22, 'bold')
FONT_NEPALI = ('Kalimati', 20, 'bold')


class PlateScannerApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Nepali Number Plate Scanner")
        self.root.geometry("1100x680")
        self.root.configure(bg=C['bg0'])

        # ANPR Engine & Deduplication Tracking
        self.detector = None
        self.is_camera_running = False
        self.cap = None
        self.last_scanned_plate = ""
        self.unique_scanned_plates = set()  # Ensures each plate is listed ONLY ONE TIME

        # Build Interface
        self._build_ui()

        # Load models in background
        Thread(target=self._init_models, daemon=True).start()

    def _init_models(self):
        self.status_label.config(text="⏳ Loading AI Models...", fg=C['yellow'])
        self.detector = NepaliANPRDetector(auto_load=True)
        if self.detector.models_loaded:
            self.root.after(0, lambda: self.status_label.config(text="🟢 ANPR System Ready", fg=C['green']))
        else:
            self.root.after(0, lambda: self.status_label.config(text="🔴 Model Loading Failed", fg=C['red']))

    def _build_ui(self):
        # ── Header Bar ───────────────────────────────────────────────────────
        hdr = tk.Frame(self.root, bg=C['bg1'], height=60)
        hdr.pack(fill='x', side='top')
        hdr.pack_propagate(False)

        title_lbl = tk.Label(hdr, text="📷 NEPALI NUMBER PLATE SCANNER", font=FONT_TITLE, fg=C['txt0'], bg=C['bg1'])
        title_lbl.pack(side='left', padx=20, pady=12)

        self.status_label = tk.Label(hdr, text="⏳ Initializing...", font=FONT_BODY, fg=C['yellow'], bg=C['bg1'])
        self.status_label.pack(side='right', padx=20)

        # ── Main Layout (Left: Video, Right: Plate Info) ────────────────────
        main_frame = tk.Frame(self.root, bg=C['bg0'])
        main_frame.pack(fill='both', expand=True, padx=16, pady=16)

        # Left Container (Video Feed & Controls)
        left_col = tk.Frame(main_frame, bg=C['bg1'], bd=1, relief='solid')
        left_col.pack(side='left', fill='both', expand=True, padx=(0, 10))

        # Video Canvas Label
        self.video_label = tk.Label(left_col, bg='#000000', text="No Video Stream\n\nClick 'Start Camera' or 'Open Image/Video'",
                                    font=FONT_HEADER, fg=C['txt1'])
        self.video_label.pack(fill='both', expand=True, padx=12, pady=12)

        # Control Buttons Bar
        ctrl_bar = tk.Frame(left_col, bg=C['bg1'])
        ctrl_bar.pack(fill='x', padx=12, pady=(0, 12))

        btn_cam = tk.Button(ctrl_bar, text="📹 Start Camera", font=FONT_BODY, bg=C['accent'], fg='white',
                            activebackground=C['bg3'], activeforeground='white', bd=0, padx=16, pady=8,
                            command=self.toggle_camera)
        btn_cam.pack(side='left', padx=4)

        btn_img = tk.Button(ctrl_bar, text="🖼 Open Image", font=FONT_BODY, bg=C['bg2'], fg=C['txt0'],
                            activebackground=C['bg3'], activeforeground='white', bd=0, padx=16, pady=8,
                            command=self.open_image)
        btn_img.pack(side='left', padx=4)

        btn_vid = tk.Button(ctrl_bar, text="🎬 Open Video", font=FONT_BODY, bg=C['bg2'], fg=C['txt0'],
                            activebackground=C['bg3'], activeforeground='white', bd=0, padx=16, pady=8,
                            command=self.open_video)
        btn_vid.pack(side='left', padx=4)

        btn_scan = tk.Button(ctrl_bar, text="⚡ Scan Current Frame", font=FONT_BODY, bg=C['green'], fg='white',
                             activebackground=C['bg3'], activeforeground='white', bd=0, padx=16, pady=8,
                             command=self.scan_current_frame)
        btn_scan.pack(side='right', padx=4)

        # Right Container (Results & History)
        right_col = tk.Frame(main_frame, bg=C['bg1'], width=380, bd=1, relief='solid')
        right_col.pack(side='right', fill='both', padx=(10, 0))
        right_col.pack_propagate(False)

        # Detection Result Card
        res_card = tk.LabelFrame(right_col, text=" SCAN RESULTS ", font=FONT_HEADER, fg=C['accent'], bg=C['bg1'], bd=1, relief='groove')
        res_card.pack(fill='x', padx=12, pady=12)

        # Cropped Plate Preview Image
        self.crop_label = tk.Label(res_card, text="[ Cropped Plate Preview ]", bg=C['bg0'], fg=C['txt1'], height=4)
        self.crop_label.pack(fill='x', padx=12, pady=8)

        # Formatted English Plate
        tk.Label(res_card, text="NUMBER PLATE:", font=FONT_BODY, fg=C['txt1'], bg=C['bg1']).pack(anchor='w', padx=12, pady=(4, 0))
        self.plate_text_lbl = tk.Label(res_card, text="----", font=FONT_PLATE, fg=C['green'], bg=C['bg1'])
        self.plate_text_lbl.pack(anchor='w', padx=12, pady=(0, 6))

        # Nepali Script Plate
        tk.Label(res_card, text="NEPALI SCRIPT:", font=FONT_BODY, fg=C['txt1'], bg=C['bg1']).pack(anchor='w', padx=12, pady=(4, 0))
        self.nepali_text_lbl = tk.Label(res_card, text="----", font=FONT_NEPALI, fg=C['yellow'], bg=C['bg1'])
        self.nepali_text_lbl.pack(anchor='w', padx=12, pady=(0, 6))

        # Vehicle Type Badge
        tk.Label(res_card, text="VEHICLE TYPE:", font=FONT_BODY, fg=C['txt1'], bg=C['bg1']).pack(anchor='w', padx=12, pady=(4, 0))
        self.vtype_lbl = tk.Label(res_card, text="--", font=FONT_HEADER, fg=C['txt0'], bg=C['bg2'], padx=8, pady=2)
        self.vtype_lbl.pack(anchor='w', padx=12, pady=(0, 10))

        # Scanned History List
        hist_card = tk.LabelFrame(right_col, text=" RECENT SCANS ", font=FONT_HEADER, fg=C['accent'], bg=C['bg1'], bd=1, relief='groove')
        hist_card.pack(fill='both', expand=True, padx=12, pady=(0, 12))

        columns = ('time', 'plate', 'vtype')
        self.history_tree = ttk.Treeview(hist_card, columns=columns, show='headings', height=10)
        self.history_tree.heading('time', text='Time')
        self.history_tree.heading('plate', text='Plate Number')
        self.history_tree.heading('vtype', text='Type')
        self.history_tree.column('time', width=80)
        self.history_tree.column('plate', width=180)
        self.history_tree.column('vtype', width=60)
        self.history_tree.pack(fill='both', expand=True, padx=6, pady=6)

    # ── Camera & Video Actions ───────────────────────────────────────────────

    def toggle_camera(self):
        if self.is_camera_running:
            self.stop_camera()
        else:
            self.start_camera()

    def start_camera(self):
        if self.cap is not None:
            self.cap.release()
        self.cap = cv2.VideoCapture(0)  # Default webcam
        if not self.cap.isOpened():
            messagebox.showerror("Error", "Could not open camera stream.")
            return
        self.is_camera_running = True
        self.status_label.config(text="🔴 Live Camera Running", fg=C['red'])
        Thread(target=self._video_loop, daemon=True).start()

    def stop_camera(self):
        self.is_camera_running = False
        if self.cap is not None:
            self.cap.release()
            self.cap = None
        self.video_label.configure(image='', text="Camera Stopped")
        self.status_label.config(text="🟢 ANPR System Ready", fg=C['green'])

    def open_image(self):
        self.stop_camera()
        fp = filedialog.askopenfilename(filetypes=[("Image Files", "*.jpg;*.jpeg;*.png;*.bmp;*.webp")])
        if not fp:
            return
        frame = cv2.imread(fp)
        if frame is not None:
            self._display_frame(frame)
            self._process_frame_detection(frame)

    def open_video(self):
        self.stop_camera()
        fp = filedialog.askopenfilename(filetypes=[("Video Files", "*.mp4;*.avi;*.mov;*.mkv")])
        if not fp:
            return
        self.cap = cv2.VideoCapture(fp)
        if not self.cap.isOpened():
            messagebox.showerror("Error", "Could not open video file.")
            return
        self.is_camera_running = True
        self.status_label.config(text="🎬 Video Playing", fg=C['yellow'])
        Thread(target=self._video_loop, daemon=True).start()

    def _video_loop(self):
        frame_idx = 0
        while self.is_camera_running and self.cap is not None and self.cap.isOpened():
            ret, frame = self.cap.read()
            if not ret:
                break
            frame_idx += 1
            self.current_frame = frame.copy()
            self._display_frame(frame)

            # Process detection every 5 frames
            if frame_idx % 5 == 0 and self.detector and self.detector.models_loaded:
                self._process_frame_detection(frame)

            time.sleep(0.03)
        self.is_camera_running = False

    def scan_current_frame(self):
        if hasattr(self, 'current_frame') and self.current_frame is not None:
            self._process_frame_detection(self.current_frame, force=True)
        else:
            messagebox.showinfo("Info", "No active frame to scan. Please start camera or open an image.")

    # ── Detection & UI Updates ───────────────────────────────────────────────

    def _display_frame(self, frame):
        h, w = frame.shape[:2]
        target_w, target_h = 640, 480
        scale = min(target_w / w, target_h / h)
        nw, nh = int(w * scale), int(h * scale)
        resized = cv2.resize(frame, (nw, nh))
        rgb = cv2.cvtColor(resized, cv2.COLOR_BGR2RGB)
        img = Image.fromarray(rgb)
        imgtk = ImageTk.PhotoImage(image=img)
        self.video_label.imgtk = imgtk
        self.video_label.configure(image=imgtk, text="")

    def _process_frame_detection(self, frame, force=False):
        if self.detector is None or not self.detector.models_loaded:
            return

        plate = self.detector.detect_number_plate(frame)
        if plate and not plate.startswith("⚠"):
            if plate != self.last_scanned_plate or force:
                self.last_scanned_plate = plate
                nepali = plate_to_nepali_script(plate)
                vtype = self.detector.guess_vehicle_type(frame)
                crop, _ = self.detector.crop_plate_region(frame)

                # Update UI elements
                self.root.after(0, lambda: self._update_result_ui(plate, nepali, vtype, crop))

    def _update_result_ui(self, plate, nepali, vtype, crop):
        self.plate_text_lbl.config(text=plate)
        self.nepali_text_lbl.config(text=nepali)
        self.vtype_lbl.config(text=f"  {vtype}  ")

        # Display cropped plate image
        if crop is not None and crop.size > 0:
            ch, cw = crop.shape[:2]
            scale = min(280 / max(cw, 1), 70 / max(ch, 1))
            nw, nh = int(cw * scale), int(ch * scale)
            if nw > 0 and nh > 0:
                crop_resized = cv2.resize(crop, (nw, nh))
                crop_rgb = cv2.cvtColor(crop_resized, cv2.COLOR_BGR2RGB)
                c_img = Image.fromarray(crop_rgb)
                c_imgtk = ImageTk.PhotoImage(image=c_img)
                # pyrefly: ignore [missing-attribute]
                self.crop_label.imgtk = c_imgtk
                self.crop_label.config(image=c_imgtk, text="")

        # List ONLY ONE TIME: Only insert into history if it hasn't been logged yet
        if plate not in self.unique_scanned_plates:
            self.unique_scanned_plates.add(plate)
            t_str = time.strftime("%H:%M:%S")
            self.history_tree.insert('', 0, values=(t_str, plate, vtype))


def main():
    root = tk.Tk()
    app = PlateScannerApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()