import cv2
import os
import glob
import numpy as np

# Set input and output paths
input_folder = "/mmfs1/projects/brent.hulke/PhenotypeImages/Video/Output/bis_ve/split_crop"
output_folder = "/mmfs1/projects/brent.hulke/PhenotypeImages/Video/Output/bis_ve/ROI"

os.makedirs(output_folder, exist_ok=True)

# Triangle mask function
def apply_triangle_mask(frame, direction='left'):
    h, w = frame.shape[:2]
    mask = np.ones_like(frame, dtype=np.uint8) * 255

    if direction == 'left':
        pts = np.array([[0, 0], [0, 500], [300, 0]], np.int32)
    else:  # right
        pts = np.array([[w, 0], [w - 300, 0], [w, 500]], np.int32)

    cv2.fillPoly(mask, [pts], (0, 0, 0))
    return cv2.bitwise_and(frame, mask)

# Process a single video
def process_video(video_path, direction):
    filename = os.path.basename(video_path)
    print(f"→ Starting: {filename} | Direction: {direction}")

    cap = cv2.VideoCapture(video_path)
    if not cap.isOpened():
        print(f"Failed to open video: {video_path}")
        return

    fps = cap.get(cv2.CAP_PROP_FPS)
    w = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    h = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))

    out_path = os.path.join(output_folder, filename)
    fourcc = cv2.VideoWriter_fourcc(*'mp4v')
    out = cv2.VideoWriter(out_path, fourcc, fps, (w, h))

    frame_count = 0
    while cap.isOpened():
        ret, frame = cap.read()
        if not ret:
            break
        masked_frame = apply_triangle_mask(frame, direction)
        out.write(masked_frame)
        frame_count += 1

    cap.release()
    out.release()
    print(f"Finished: {filename} | Total frames processed: {frame_count}")

# Debug file discovery
print("🔍 Searching for videos in:", input_folder)
video_files = glob.glob(os.path.join(input_folder, "*.mp4"))
print(f"Found {len(video_files)} video(s): {[os.path.basename(f) for f in video_files]}")

# Process each video based on prefix
for video_path in video_files:
    filename = os.path.basename(video_path)
    print(f"Checking file: {filename}")

    if filename.startswith("cropped_left_B_VE"):
        print("🡺 Detected LEFT triangle needed")
        process_video(video_path, direction='left')
    elif filename.startswith("cropped_right_B_VE"):
        print("🡺 Detected RIGHT triangle needed")
        process_video(video_path, direction='right')
    else:
        print("Skipping unrecognized file:", filename)
