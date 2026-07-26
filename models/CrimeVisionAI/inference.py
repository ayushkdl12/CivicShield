"""Inference utilities for the Hugging Face Space.
Adapted from the local demo — downloads the fine-tuned checkpoint from a
HF Model repo at first use, and manages VRAM/RAM by lazy-loading one of
three models at a time.
"""

from __future__ import annotations

from pathlib import Path
from typing import Optional

import numpy as np
import torch
import torch.nn.functional as F
from PIL import Image

import config_local as config
from descriptive_prompts import PROMPTS

# ── Display names ─────────────────────────────────────────────────────────
CLASS_DISPLAY = {
    "Abuse": "Abuse",
    "Arrest": "Arrest",
    "Arson": "Arson",
    "Assault": "Assault",
    "Burglary": "Burglary",
    "Explosion": "Explosion",
    "Fighting": "Fighting",
    "Normal_Videos_event": "Normal",
    "RoadAccidents": "Road Accident",
    "Robbery": "Robbery",
    "Shooting": "Shooting",
    "Shoplifting": "Shoplifting",
    "Stealing": "Stealing",
    "Vandalism": "Vandalism",
}

_CLASS_PROMPT_SHORT = {
    "Abuse": "abuse", "Arrest": "arrest", "Arson": "arson", "Assault": "assault",
    "Burglary": "burglary", "Explosion": "explosion", "Fighting": "fighting",
    "Normal_Videos_event": "normal activity", "RoadAccidents": "road accident",
    "Robbery": "robbery", "Shooting": "shooting", "Shoplifting": "shoplifting",
    "Stealing": "stealing", "Vandalism": "vandalism",
}

# ── Module state ──────────────────────────────────────────────────────────
_device: Optional[torch.device] = None
_xclip_ft = None
_xclip_zs = None
_clip = None
_current_model: Optional[str] = None
_checkpoint_path: Optional[Path] = None


def _get_device() -> torch.device:
    global _device
    if _device is None:
        _device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    return _device


def _get_checkpoint_path() -> Path:
    """Download the fine-tuned checkpoint from the HF Model repo on first call."""
    global _checkpoint_path
    if _checkpoint_path is not None and _checkpoint_path.exists():
        return _checkpoint_path

    from huggingface_hub import hf_hub_download
    print(f"[inference] Downloading checkpoint from {config.HF_MODEL_REPO}...")
    p = hf_hub_download(
        repo_id=config.HF_MODEL_REPO,
        filename=config.HF_MODEL_FILENAME,
        repo_type="model",
    )
    _checkpoint_path = Path(p)
    print(f"[inference] Checkpoint cached at {_checkpoint_path}")
    return _checkpoint_path


def _pad_frames(frames: list[Image.Image], num_frames: int) -> list[Image.Image]:
    if len(frames) == 0:
        raise ValueError("No frames provided")
    frames = list(frames[:num_frames])
    while len(frames) < num_frames:
        frames.append(frames[-1])
    return frames


def _unload(name: str) -> None:
    global _xclip_ft, _xclip_zs, _clip
    if name == "ft":
        _xclip_ft = None
    elif name == "xclip_zs":
        _xclip_zs = None
    elif name == "clip":
        _clip = None
    if torch.cuda.is_available():
        torch.cuda.empty_cache()


def _switch_to(target: str) -> None:
    global _current_model
    if _current_model is not None and _current_model != target:
        _unload(_current_model)
        _current_model = None


def unload_all_models() -> None:
    global _xclip_ft, _xclip_zs, _clip, _current_model
    _xclip_ft = None
    _xclip_zs = None
    _clip = None
    _current_model = None
    if torch.cuda.is_available():
        torch.cuda.empty_cache()


# ── Frame extraction ──────────────────────────────────────────────────────


def extract_frames_from_video(video_path: str, num_frames: int = 8) -> list[Image.Image]:
    import decord
    decord.bridge.set_bridge("native")
    vr = decord.VideoReader(str(video_path), num_threads=1)
    total = len(vr)
    if total == 0:
        return []
    indices = np.linspace(0, total - 1, num_frames, dtype=int)
    frames_np = vr.get_batch(indices).asnumpy()
    return [Image.fromarray(frames_np[i]) for i in range(len(frames_np))]


# ── Model loaders ─────────────────────────────────────────────────────────


def _load_xclip_finetuned():
    from transformers import XCLIPModel, XCLIPProcessor

    device = _get_device()
    processor = XCLIPProcessor.from_pretrained("microsoft/xclip-base-patch16")
    model = XCLIPModel.from_pretrained("microsoft/xclip-base-patch16")

    ckpt_path = _get_checkpoint_path()
    cp = torch.load(ckpt_path, map_location=device, weights_only=True)
    model.load_state_dict(cp["model_state_dict"])
    model = model.to(device).eval()

    text_embeds = _compute_descriptive_text_embeds_xclip(model, processor, device)
    return model, processor, text_embeds


def _load_xclip_zero_shot():
    from transformers import XCLIPModel, XCLIPProcessor

    device = _get_device()
    processor = XCLIPProcessor.from_pretrained("microsoft/xclip-base-patch16")
    model = XCLIPModel.from_pretrained("microsoft/xclip-base-patch16").to(device).eval()

    texts = [f"a surveillance video of {_CLASS_PROMPT_SHORT[c]}" for c in config.CLASSES]
    all_embeds = []
    with torch.inference_mode():
        for t in texts:
            ti = processor.tokenizer(
                t, return_tensors="pt", padding="max_length",
                truncation=True, max_length=77,
            ).to(device)
            te = model.get_text_features(**ti).pooler_output
            te = F.normalize(te, dim=-1)
            all_embeds.append(te)
    text_embeds = torch.cat(all_embeds, dim=0)
    return model, processor, text_embeds


def _load_clip_zero_shot():
    from transformers import CLIPModel, CLIPProcessor

    device = _get_device()
    processor = CLIPProcessor.from_pretrained("openai/clip-vit-base-patch16")
    model = CLIPModel.from_pretrained("openai/clip-vit-base-patch16").to(device).eval()

    texts = [f"a surveillance video of {_CLASS_PROMPT_SHORT[c]}" for c in config.CLASSES]
    with torch.inference_mode():
        text_inputs = processor(text=texts, return_tensors="pt", padding=True).to(device)
        text_embeds = model.get_text_features(**text_inputs).pooler_output
        text_embeds = F.normalize(text_embeds, dim=-1)
    return model, processor, text_embeds


def _compute_descriptive_text_embeds_xclip(model, processor, device):
    all_embeds = []
    with torch.inference_mode():
        for cls in config.CLASSES:
            prompts = PROMPTS[cls]
            cls_embeds = []
            for p in prompts:
                ti = processor.tokenizer(
                    p, return_tensors="pt", padding="max_length",
                    truncation=True, max_length=77,
                ).to(device)
                te = model.get_text_features(**ti).pooler_output
                te = F.normalize(te, dim=-1)
                cls_embeds.append(te)
            avg = F.normalize(
                torch.mean(torch.cat(cls_embeds), dim=0, keepdim=True), dim=-1
            )
            all_embeds.append(avg)
    return torch.cat(all_embeds, dim=0)


# ── Shared result formatter ───────────────────────────────────────────────


def _format_result(sims_row: torch.Tensor) -> dict:
    probs = F.softmax(sims_row, dim=-1).detach().cpu().numpy()
    order = np.argsort(-probs)
    top3_idx = order[:3]
    top3_labels = [CLASS_DISPLAY[config.CLASSES[i]] for i in top3_idx]
    top3_scores = [float(probs[i]) for i in top3_idx]
    all_scores = {
        CLASS_DISPLAY[config.CLASSES[i]]: float(probs[i])
        for i in range(len(config.CLASSES))
    }
    return {"top3_labels": top3_labels, "top3_scores": top3_scores, "all_scores": all_scores}


# ── Prediction entry points ───────────────────────────────────────────────


def predict_ours(frames: list[Image.Image]) -> dict:
    global _xclip_ft, _current_model
    _switch_to("ft")
    if _xclip_ft is None:
        _xclip_ft = _load_xclip_finetuned()
        _current_model = "ft"
    model, processor, text_embeds = _xclip_ft
    device = _get_device()

    frames = _pad_frames(frames, config.NUM_FRAMES)

    inputs = processor(
        images=frames,
        return_tensors="pt"
    )

    pixel_values = inputs["pixel_values"].to(device)


    with torch.inference_mode():
        vid_embeds = model.get_video_features(pixel_values=pixel_values).pooler_output
        vid_embeds = F.normalize(vid_embeds, dim=-1)
        sims = vid_embeds @ text_embeds.T
    return _format_result(sims[0])
def predict_xclip_zs(frames: list[Image.Image]) -> dict:
    global _xclip_zs, _current_model
    _switch_to("xclip_zs")
    if _xclip_zs is None:
        _xclip_zs = _load_xclip_zero_shot()
        _current_model = "xclip_zs"
    model, processor, text_embeds = _xclip_zs
    device = _get_device()
    frames = _pad_frames(frames, config.NUM_FRAMES)
    inputs = processor(images=frames, return_tensors="pt")
    pixel_values = inputs["pixel_values"].to(device)
    with torch.inference_mode():
        vid_embeds = model.get_video_features(pixel_values=pixel_values).pooler_output
        vid_embeds = F.normalize(vid_embeds, dim=-1)
        sims = vid_embeds @ text_embeds.T
    return _format_result(sims[0])


def predict_clip_zs(frames: list[Image.Image]) -> dict:
    global _clip, _current_model
    _switch_to("clip")
    if _clip is None:
        _clip = _load_clip_zero_shot()
        _current_model = "clip"
    model, processor, text_embeds = _clip
    device = _get_device()
    if len(frames) == 0:
        raise ValueError("No frames provided")
    mid = frames[len(frames) // 2]
    inputs = processor(images=mid, return_tensors="pt")
    pixel_values = inputs["pixel_values"].to(device)
    with torch.inference_mode():
        img_embeds = model.get_image_features(pixel_values=pixel_values).pooler_output
        img_embeds = F.normalize(img_embeds, dim=-1)
        sims = img_embeds @ text_embeds.T
    return _format_result(sims[0])