from huggingface_hub import hf_hub_download

print("Downloading model...")

path = hf_hub_download(
    repo_id="yashppawar/xclip-ucf-crime",
    filename="best_model.pt"
)

print("Downloaded successfully!")
print(path)