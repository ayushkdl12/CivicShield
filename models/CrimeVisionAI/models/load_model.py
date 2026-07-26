import torch
from transformers import XCLIPModel
from huggingface_hub import hf_hub_download

print("Loading base model...")

model = XCLIPModel.from_pretrained(
    "microsoft/xclip-base-patch16"
)

print("Downloading checkpoint...")

checkpoint_path = hf_hub_download(
    repo_id="yashppawar/xclip-ucf-crime",
    filename="best_model.pt"
)

print("Loading checkpoint...")

ckpt = torch.load(
    checkpoint_path,
    map_location="cpu",
    weights_only=True
)

missing, unexpected = model.load_state_dict(
    ckpt["model_state_dict"],
    strict=False
)

print("\nMODEL LOADED SUCCESSFULLY")
print("\nMissing Keys:", len(missing))
print("Unexpected Keys:", len(unexpected))