from inference import inference

video = r"D:\CrimeVisionAI\data\test.avi"

print("Extracting frames...")

frames = inference.extract_frames_from_video(video)

print("Frames extracted:", len(frames))

print("Running prediction...")

result = inference.predict_ours(frames)

print(result)