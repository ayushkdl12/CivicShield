"""Minimal config for the Hugging Face Space.
A stripped-down version of the project's config.py — only the constants
needed at inference time. Dataset paths are removed since the Space runs
with the bundled example videos only.
"""

from pathlib import Path

# ── Classes (14 total: 13 anomaly + Normal) ───────────────────────────────
CLASSES = [
    "Abuse", "Arrest", "Arson", "Assault", "Burglary",
    "Explosion", "Fighting", "Normal_Videos_event",
    "RoadAccidents", "Robbery", "Shooting",
    "Shoplifting", "Stealing", "Vandalism",
]
NUM_CLASSES = len(CLASSES)

# ── Inference ─────────────────────────────────────────────────────────────
NUM_FRAMES = 8
IMAGE_SIZE = 224
NUM_PROMPTS_PER_CLASS = 5

# ── Paths (relative to this file) ─────────────────────────────────────────
APP_DIR = Path(__file__).resolve().parent
EXAMPLES_DIR = APP_DIR / "examples"
PLOTS_DIR = APP_DIR

# Fine-tuned checkpoint is downloaded from the HF Model repo at startup.
# Set HF_MODEL_REPO to the repo ID holding best_model.pt.
HF_MODEL_REPO = "yashppawar/xclip-ucf-crime"
HF_MODEL_FILENAME = "best_model.pt"