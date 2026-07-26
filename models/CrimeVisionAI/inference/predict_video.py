import cv2
import torch
import numpy as np

from huggingface_hub import hf_hub_download
from transformers import XCLIPModel

# -----------------------
# Classes
# -----------------------

classes = [
    "Abuse",
    "Arrest",
    "Arson",
    "Assault",
    "Burglary",
    "Explosion",
    "Fighting",
    "NormalVideos",
    "RoadAccidents",
    "Robbery",
    "Shooting",
    "Shoplifting",
    "Stealing",
    "Vandalism"
]

# -----------------------
# Load Model
# -----------------------

model = XCLIPModel.from_pretrained(
    "microsoft/xclip-base-patch16"
)

checkpoint = hf_hub_download(
    "yashppawar/xclip-ucf-crime",
    "best_model.pt"
)

ckpt = torch.load(
    checkpoint,
    map_location="cpu",
    weights_only=True
)

model.load_state_dict(ckpt["model_state_dict"])
model.eval()

print("Model loaded.")
video_path = r"D:\CrimeVisionAI\data\test.avi"

cap = cv2.VideoCapture(video_path)

if not cap.isOpened():
    print("Cannot open video")
    exit()

frames = []

while True:

    ret, frame = cap.read()

    if not ret:
        break

    frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

    frames.append(frame)

cap.release()

print("Frames extracted:", len(frames))
num_frames = 8

indices = np.linspace(
    0,
    len(frames) - 1,
    num_frames,
    dtype=int
)

sampled_frames = [frames[i] for i in indices]

print("Frames selected:", len(sampled_frames))

processed_frames = []

for frame in sampled_frames:

    frame = cv2.resize(frame, (224, 224))

    processed_frames.append(frame)

print(processed_frames[0].shape)