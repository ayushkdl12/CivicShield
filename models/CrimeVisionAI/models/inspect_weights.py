import torch
from huggingface_hub import hf_hub_download

checkpoint = hf_hub_download(
    "yashppawar/xclip-ucf-crime",
    "best_model.pt"
)

ckpt = torch.load(
    checkpoint,
    map_location="cpu",
    weights_only=True
)

state = ckpt["model_state_dict"]

print("Number of tensors:", len(state))
print()

print("Last 30 keys:\n")

for k in list(state.keys())[-30:]:
    print(k)