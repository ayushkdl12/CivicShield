from inference import extract_frames_from_video
from inference import predict_ours

video = "data/test.mp4"

print("=================================")
print("      CrimeVisionAI")
print("=================================\n")

print("Loading video...")

frames = extract_frames_from_video(video)
print("\nFrame Information")

print("----------------------")

print("Number of frames:", len(frames))

print("Type:", type(frames[0]))

print("Size:", frames[0].size)

print(f"{len(frames)} frames extracted.\n")

print("Running AI prediction...\n")

result = predict_ours(frames)

print("Top Predictions\n")

for i in range(3):
    label = result["top3_labels"][i]
    score = result["top3_scores"][i] * 100

    print(f"{i+1}. {label:15} {score:.2f}%")

print("\n=================================")