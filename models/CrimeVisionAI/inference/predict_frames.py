import cv2

video_path = r"D:\CrimeVisionAI\data\test.avi"

cap = cv2.VideoCapture(video_path)

print("Opened:", cap.isOpened())

count = 0

while True:
    ret, frame = cap.read()

    if not ret:
        print("No more frames.")
        break

    print("Frame", count, frame.shape)
    count += 1

cap.release()

print("Total frames:", count)