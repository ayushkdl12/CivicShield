"""Gradio app for the Hugging Face Space.
Adapted from the local demo. Entry point: `app.py` at the Space root.
"""

from __future__ import annotations

import json
from pathlib import Path

import gradio as gr

import config_local as config
from descriptive_prompts import PROMPTS
from inference import (
    CLASS_DISPLAY,
    extract_frames_from_video,
    predict_clip_zs,
    predict_ours,
    predict_xclip_zs,
)
from example_videos import EXAMPLES, get_example_video_paths

APP_DIR = Path(__file__).resolve().parent
PLOTS_DIR = APP_DIR

# Map filename -> example dict for ground-truth display
_EXAMPLE_BY_FILENAME: dict[str, dict] = {
    f"{ex['name']}.mp4": ex for ex in EXAMPLES
}


def _prepare_examples() -> list[list]:
    paths = get_example_video_paths(APP_DIR / "examples")
    return [[str(p)] for p in paths if p.exists()]


# ── Tab 1: Live Prediction ────────────────────────────────────────────────


def classify_video(video_file: str | None, progress=gr.Progress()) -> tuple:
    if not video_file:
        return None, None, "_Pick an example or upload a video to begin._"

    progress(0.1, desc="Extracting 8 frames from video...")
    try:
        frames = extract_frames_from_video(video_file, num_frames=config.NUM_FRAMES)
    except Exception as e:
        return None, None, f"**Error extracting frames:** {e}"

    progress(0.5, desc="Running fine-tuned X-CLIP inference (may take 30-60s on CPU)...")
    try:
        result = predict_ours(frames)
    except Exception as e:
        return None, None, f"**Error during inference:** {e}"

    gallery = [(frame, f"Frame {i+1}/8") for i, frame in enumerate(frames)]
    label_dict = result["all_scores"]

    filename = Path(video_file).name
    gt_msg = ""
    if filename in _EXAMPLE_BY_FILENAME:
        ex = _EXAMPLE_BY_FILENAME[filename]
        gt_display = CLASS_DISPLAY[ex["category"]]
        pred = result["top3_labels"][0]
        scenario = ex.get("scenario", "")
        preds = ex.get("preds", {})
        scenario_tag = {
            "ALL_PASS": "\U0001f7e2 All 3 methods agree",
            "OURS_ONLY": "\U0001f4a1 Only Ours gets this right",
            "ALL_FAIL": "\U0001f534 Known failure: all 3 methods are wrong",
        }.get(scenario, "")

        ok_icon = "\u2705" if pred == gt_display else "\u274c"
        header = f"### {ok_icon} Ground Truth: **{gt_display}**   Predicted: **{pred}**"
        if scenario_tag:
            header += f"\n\n{scenario_tag}"
        if preds:
            header += (
                f"\n\n| Method | Prediction |\n|---|---|\n"
                f"| CLIP zero-shot | {preds.get('clip', '?')} |\n"
                f"| X-CLIP zero-shot | {preds.get('xclip', '?')} |\n"
                f"| **Ours** | **{pred}** |\n"
            )
        header += f"\n\n_{ex['note']}_"
        gt_msg = header
    else:
        gt_msg = f"### Predicted: **{result['top3_labels'][0]}**"

    progress(1.0, desc="Done!")
    return gallery, label_dict, gt_msg


# ── Tab 2: Method Comparison ──────────────────────────────────────────────


def compare_methods(video_file: str | None, progress=gr.Progress()) -> tuple:
    if not video_file:
        empty = {"(no video)": 1.0}
        return None, empty, empty, empty, "Please upload or select a video first."

    progress(0.05, desc="Extracting frames...")
    try:
        frames = extract_frames_from_video(video_file, num_frames=config.NUM_FRAMES)
    except Exception as e:
        empty = {"(error)": 1.0}
        return None, empty, empty, empty, f"Error: {e}"

    gallery = [(frame, f"Frame {i+1}/8") for i, frame in enumerate(frames)]

    progress(0.20, desc="Running CLIP zero-shot...")
    clip_result = predict_clip_zs(frames)

    progress(0.50, desc="Running X-CLIP zero-shot...")
    xclip_result = predict_xclip_zs(frames)

    progress(0.80, desc="Running our fine-tuned model...")
    ours_result = predict_ours(frames)

    filename = Path(video_file).name
    gt_msg = ""
    if filename in _EXAMPLE_BY_FILENAME:
        ex = _EXAMPLE_BY_FILENAME[filename]
        gt = CLASS_DISPLAY[ex["category"]]
        clip_ok = "\u2705" if clip_result["top3_labels"][0] == gt else "\u274c"
        xclip_ok = "\u2705" if xclip_result["top3_labels"][0] == gt else "\u274c"
        ours_ok = "\u2705" if ours_result["top3_labels"][0] == gt else "\u274c"
        gt_msg = (
            f"### Ground Truth: **{gt}**\n"
            f"- CLIP zero-shot: {clip_ok} (predicted: {clip_result['top3_labels'][0]})\n"
            f"- X-CLIP zero-shot: {xclip_ok} (predicted: {xclip_result['top3_labels'][0]})\n"
            f"- **Ours:** {ours_ok} (predicted: {ours_result['top3_labels'][0]})\n\n"
            f"_{ex['note']}_"
        )

    progress(1.0, desc="Done!")
    return gallery, clip_result["all_scores"], xclip_result["all_scores"], ours_result["all_scores"], gt_msg


# ── Tab 3: How It Works ──────────────────────────────────────────────────


HOW_IT_WORKS_INTRO = """
## The Idea
Standard zero-shot classifiers ask a video-language model: *"Is this a video of robbery?"*
The model has only the **word** to work with.
We instead train it with rich, scene-level descriptions:
- **Training (per video):** Each of 532 training videos gets a unique description from Gemini Flash.
- **Inference (per class):** 5 hand-crafted descriptive prompts per class are averaged to form
  the class embedding.
This gives the text encoder much more information about *what each crime actually looks like*.
## Pipeline
```
[Video] -> [Extract 8 frames] -> [X-CLIP visual encoder] -> [Video embedding]
                                                                        |
                                                                        v
[LLM description] -> [X-CLIP text encoder] -> [Text embedding] -> [Cosine similarity] -> [Class]
```
## What's frozen vs. trained
We freeze the first 9 of 12 transformer blocks in both encoders, training only:
- The last 3 transformer blocks (visual + text)
- X-CLIP's cross-frame communication module (CCT)
- The multi-frame integration transformer (MIT)
- Projection heads
That's about **50M trainable parameters out of 195M** (~25%).
"""


SAMPLE_TRAINING_DESC = """**An example Gemini description** from the training set (Robbery):
> _A dimly lit convenience store is shown. A person wearing dark clothing and a hood enters the frame holding what appears to be a firearm, pointing it at the cashier behind the counter. The cashier raises their hands in apparent compliance. The aggressor moves quickly around the counter area, and after several seconds of tense interaction leaves through the main door. The confrontation is brief but clearly threatening, and the victim's body language (raised hands, stiff posture) indicates they perceive a real threat._
Every training video has its own unique paragraph like this one, generated by Gemini Flash over 8 sampled frames.
"""


def _format_sample_prompts() -> str:
    prompts = PROMPTS["Robbery"]
    out = "**Inference prompts for `Robbery`** (averaged into one class embedding):\n\n"
    for i, p in enumerate(prompts, 1):
        out += f"{i}. *{p}*\n"
    return out


# ── Tab 4: Results ────────────────────────────────────────────────────────


RESULTS_INTRO = """
## Results on UCF-Crime Action Recognition Test Set
168 test videos, 14 classes, 12 samples per class.
| Method | Accuracy | F1 (macro) | AUC-ROC |
|---|---|---|---|
| CLIP zero-shot | 23.2% | 21.0% | 0.77 |
| X-CLIP zero-shot | 17.3% | 13.9% | 0.70 |
| **Ours (X-CLIP + LLM descriptions)** | **26.2%** | **22.1%** | **0.80** |
The 10-point AUC-ROC improvement (0.70 -> 0.80) over the base X-CLIP shows the model
has learned meaningful structure even when its top-1 pick is wrong.
"""


def build_app() -> gr.Blocks:
    examples_list = _prepare_examples()

    with gr.Blocks(title="X-CLIP Crime Classifier") as app:
        gr.Markdown(
            "# Crime Detection with X-CLIP + LLM Descriptions\n\n"
            "Multi-class crime classification on the **UCF-Crime** dataset, using "
            "X-CLIP fine-tuned with per-video descriptions from Gemini Flash. "
            "**Click any example below** to see it in action. "
            "_(Running on free CPU tier — first prediction takes 30-60s while "
            "the model downloads and loads.)_"
        )

        with gr.Tabs():
            # Tab 1
            with gr.Tab("\U0001f3ac Live Prediction"):
                gr.Markdown(
                    "Pick an example below (auto-classifies) or upload your own "
                    "video and click **Classify**."
                )
                with gr.Row():
                    with gr.Column(scale=1):
                        video_input = gr.Video(label="Input Video", height=320)
                        gr.Examples(
                            examples=examples_list,
                            inputs=[video_input],
                            outputs=[],
                            fn=lambda x: x,
                            label="Example Videos (click to load and classify)",
                            examples_per_page=8,
                            run_on_click=False,
                        )
                        classify_btn = gr.Button("Classify", variant="primary", size="lg")
                    with gr.Column(scale=1):
                        gt_status = gr.Markdown("")
                        confidence = gr.Label(
                            num_top_classes=5,
                            label="Top-5 Predictions (confidence)",
                        )

                gr.Markdown("### What the model sees: 8 uniformly-sampled frames")
                frame_gallery = gr.Gallery(
                    label="Extracted Frames", columns=4, rows=2,
                    height=280, object_fit="contain",
                )

                classify_btn.click(
                    fn=classify_video, inputs=[video_input],
                    outputs=[frame_gallery, confidence, gt_status],
                )
                video_input.change(
                    fn=classify_video, inputs=[video_input],
                    outputs=[frame_gallery, confidence, gt_status],
                )

            # Tab 2
            with gr.Tab("\u2696\ufe0f Method Comparison"):
                gr.Markdown(
                    "Run the same video through all three methods. "
                    "Takes ~2-3 minutes on the free CPU tier because the three "
                    "models must be loaded sequentially."
                )
                with gr.Row():
                    with gr.Column(scale=1):
                        comp_video_input = gr.Video(label="Input Video", height=280)
                        gr.Examples(
                            examples=examples_list,
                            inputs=[comp_video_input],
                            label="Example Videos",
                            examples_per_page=8,
                        )
                        compare_btn = gr.Button("Run Comparison", variant="primary", size="lg")
                    with gr.Column(scale=1):
                        comp_gt = gr.Markdown("")

                with gr.Row():
                    with gr.Column():
                        gr.Markdown("### CLIP zero-shot")
                        clip_label = gr.Label(num_top_classes=5)
                    with gr.Column():
                        gr.Markdown("### X-CLIP zero-shot")
                        xclip_label = gr.Label(num_top_classes=5)
                    with gr.Column():
                        gr.Markdown("### Ours (X-CLIP + LLM)")
                        ours_label = gr.Label(num_top_classes=5)

                gr.Markdown("### Frames")
                comp_gallery = gr.Gallery(
                    label="Extracted Frames", columns=4, rows=2,
                    height=240, object_fit="contain",
                )

                compare_btn.click(
                    fn=compare_methods, inputs=[comp_video_input],
                    outputs=[comp_gallery, clip_label, xclip_label, ours_label, comp_gt],
                )

            # Tab 3
            with gr.Tab("\U0001f4d6 How It Works"):
                gr.Markdown(HOW_IT_WORKS_INTRO)
                with gr.Row():
                    with gr.Column():
                        gr.Markdown("### Sample Training Description")
                        gr.Markdown(SAMPLE_TRAINING_DESC)
                    with gr.Column():
                        gr.Markdown("### Sample Inference Prompts")
                        gr.Markdown(_format_sample_prompts())

            # Tab 4
            with gr.Tab("\U0001f4ca Results"):
                gr.Markdown(RESULTS_INTRO)
                with gr.Row():
                    with gr.Column():
                        gr.Markdown("### Training Loss")
                        if (PLOTS_DIR / "training_curve.png").exists():
                            gr.Image(value=str(PLOTS_DIR / "training_curve.png"),
                                     label="Loss converges from 0.72 to 0.0005",
                                     show_label=True, height=280)
                    with gr.Column():
                        gr.Markdown("### Per-Class F1")
                        if (PLOTS_DIR / "per_class_f1.png").exists():
                            gr.Image(value=str(PLOTS_DIR / "per_class_f1.png"),
                                     label="Three-way comparison",
                                     show_label=True, height=280)
                with gr.Row():
                    with gr.Column():
                        gr.Markdown("### Confusion Matrix (Ours)")
                        if (PLOTS_DIR / "confusion_matrix.png").exists():
                            gr.Image(value=str(PLOTS_DIR / "confusion_matrix.png"),
                                     label="Robbery is consistently confused with Shoplifting",
                                     show_label=True, height=420)
                    with gr.Column():
                        gr.Markdown("### Summary Table")
                        if (PLOTS_DIR / "summary_table.png").exists():
                            gr.Image(value=str(PLOTS_DIR / "summary_table.png"),
                                     label="Method comparison",
                                     show_label=True, height=420)

        gr.Markdown(
            "---\n"
            "_Powered by [X-CLIP](https://huggingface.co/microsoft/xclip-base-patch16) "
            "fine-tuned on UCF-Crime with descriptions from "
            "[Gemini Flash](https://ai.google.dev/gemini-api). "
            "Built with [Gradio](https://gradio.app)._"
        )

    return app


if __name__ == "__main__":
    app = build_app()
    app.launch()