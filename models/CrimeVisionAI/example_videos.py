"""Curated example videos for the Hugging Face Space.
Same list as the local demo. Video files live under `./examples/` (bundled
with the Space repo).
"""

from pathlib import Path

EXAMPLES = [
    {
        "name": "Shoplifting001_x264",
        "category": "Shoplifting",
        "scenario": "ALL_PASS",
        "display_label": "[All pass] Shoplifting — easy case",
        "preds": {"clip": "Shoplifting", "xclip": "Shoplifting", "ours": "Shoplifting"},
        "note": (
            "All three methods identify the shoplifting correctly. Concealment "
            "in a retail setting is a visually distinctive pattern that even "
            "zero-shot models catch."
        ),
    },
    {
        "name": "Explosion001_x264",
        "category": "Explosion",
        "scenario": "ALL_PASS",
        "display_label": "[All pass] Explosion — bright visual signature",
        "preds": {"clip": "Explosion", "xclip": "Explosion", "ours": "Explosion"},
        "note": (
            "Fire, smoke, and shockwaves are highly distinctive. All three "
            "methods classify this correctly with high confidence."
        ),
    },
    {
        "name": "Fighting004_x264",
        "category": "Fighting",
        "scenario": "OURS_ONLY",
        "display_label": "[Ours only] Fighting — baselines guess Shooting / Arrest",
        "preds": {"clip": "Shooting", "xclip": "Arrest", "ours": "Fighting"},
        "note": (
            "Baselines are wildly off (CLIP: Shooting, X-CLIP: Arrest), while "
            "our fine-tuned model correctly identifies the physical altercation. "
            "This is exactly the kind of visual ambiguity that fine-tuning helps "
            "resolve."
        ),
    },
    {
        "name": "Stealing002_x264",
        "category": "Stealing",
        "scenario": "OURS_ONLY",
        "display_label": "[Ours only] Stealing — baselines score 0% F1 on this class",
        "preds": {"clip": "Normal", "xclip": "Road Accident", "ours": "Stealing"},
        "note": (
            "The Stealing class has 0.0% F1 for both CLIP and X-CLIP zero-shot. "
            "Our fine-tuned model learned to recognise outdoor theft from 38 "
            "training examples — a clear demonstration of the paper's central "
            "claim."
        ),
    },
    {
        "name": "Arson003_x264",
        "category": "Arson",
        "scenario": "OURS_ONLY",
        "display_label": "[Ours only] Arson — baselines confuse fire cues",
        "preds": {"clip": "Explosion", "xclip": "Road Accident", "ours": "Arson"},
        "note": (
            "CLIP mistakes deliberate fire-setting for an Explosion; X-CLIP "
            "guesses Road Accident. The LLM descriptions taught our model to "
            "distinguish the temporal build-up of arson from an instantaneous "
            "blast."
        ),
    },
    {
        "name": "Normal_Videos_150_x264",
        "category": "Normal_Videos_event",
        "scenario": "OURS_ONLY",
        "display_label": "[Ours only] Normal — baselines over-fire on benign scenes",
        "preds": {"clip": "Shoplifting", "xclip": "Arrest", "ours": "Normal"},
        "note": (
            "A calm surveillance scene. Both baselines hallucinate a crime "
            "(Shoplifting / Arrest). Our model correctly says Normal — a "
            "critical property for any real deployment, since false alarms on "
            "benign footage would make the system unusable."
        ),
    },
    {
        "name": "Robbery005_x264",
        "category": "Robbery",
        "scenario": "ALL_FAIL",
        "display_label": "[All fail] Robbery — famous confusion with Shoplifting",
        "preds": {"clip": "Shooting", "xclip": "Shoplifting", "ours": "Shoplifting"},
        "note": (
            "The paper's most visible failure: Robbery is systematically "
            "misclassified as Shoplifting (11/12 in our confusion matrix). "
            "The visual setting — retail environment, someone taking goods — "
            "overlaps too much with shoplifting for any of the three methods "
            "to distinguish the two without weapon/threat cues."
        ),
    },
    {
        "name": "Abuse005_x264",
        "category": "Abuse",
        "scenario": "ALL_FAIL",
        "display_label": "[All fail] Abuse — interpersonal violence is hard",
        "preds": {"clip": "Arrest", "xclip": "Road Accident", "ours": "Shooting"},
        "note": (
            "Abuse scored 0.0% F1 across the test set. The distinguishing cue "
            "(one-sided power dynamic between people) is extremely subtle in "
            "low-resolution surveillance footage, so all three methods guess "
            "something else entirely."
        ),
    },
]


def get_example_video_paths(examples_dir: Path | None = None) -> list[Path]:
    """Return the list of mp4 paths for all curated examples."""
    if examples_dir is None:
        examples_dir = Path(__file__).resolve().parent / "examples"
    return [examples_dir / f"{ex['name']}.mp4" for ex in EXAMPLES]
