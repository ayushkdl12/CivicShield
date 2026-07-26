import torch

checkpoint = torch.load(
    r"C:\Users\Nishan\.cache\huggingface\hub\models--yashppawar--xclip-ucf-crime\snapshots\743f483cb06f9e1e5d58fafa5d33d4c3728f32e2\best_model.pt",
    map_location="cpu"
)

print(type(checkpoint))

if isinstance(checkpoint, dict):
    print("\nKeys inside checkpoint:\n")
    for key in checkpoint.keys():
        print("-", key)
else:
    print(checkpoint)