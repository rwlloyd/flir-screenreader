import cv2
import argparse

parser = argparse.ArgumentParser(description="Capture USB camera video")
parser.add_argument("filename", help="Output video filename (e.g. video.mp4)")
parser.add_argument("--device", type=int, default=0, help="Camera device index")
parser.add_argument("--fps", type=int, default=30, help="Recording FPS")
args = parser.parse_args()

# Open USB camera
cap = cv2.VideoCapture(args.device, cv2.CAP_V4L2)

if not cap.isOpened():
    print("Error: Cannot open camera")
    exit(1)

# Get frame dimensions
width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))

# Configure video writer
fourcc = cv2.VideoWriter_fourcc(*"mp4v")
out = cv2.VideoWriter(args.filename, fourcc, args.fps, (width, height))

if not out.isOpened():
    cap.release()
    raise RuntimeError("Cannot open output video file")

print(f"Recording {width}x{height} at {args.fps} FPS")
print(f"Saving to: {args.filename}")
print("Press 'q' to stop recording")

try:
    while True:
        ret, frame = cap.read()

        if not ret:
            print("Failed to capture frame")
            break

        out.write(frame)

        cv2.imshow("Recording", frame)

        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

finally:
    cap.release()
    out.release()
    cv2.destroyAllWindows()

print("Recording saved.")