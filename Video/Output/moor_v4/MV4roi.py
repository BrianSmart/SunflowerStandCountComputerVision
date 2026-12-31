import cv2
import os
import glob
import numpy as np

input_folder = "/mmfs1/projects/brent.hulke/PhenotypeImages/Video/Output/moor_v4/split_crop"
output_folder = "/mmfs1/projects/brent.hulke/PhenotypeImages/Video/Output/moor_v4/ROI"

os.makedirs(output_folder, exist_ok=True)

def apply_triangle_mask(frame, direction='left'):
    h, w = frame.shape[:2]
    mask = np.ones_like(frame, dtype=np.uint8) * 255

    if direction == 'left':
        pts = np.array([[0, 0], [0, 450], [250, 0]], np.int32)
    else:  # right
        pts = np.array([[w, 0], [w - 250, 0], [w, 450]], np.int32)

    cv2.fillPoly(mask, [pts], (0, 0, 0))
    return cv2.bitwise_and(frame, mask)

def process_video(video_path, direction):
    filename = os.path.basename(video_path)
    cap = cv2.VideoCapture(video_path)

    fourcc = cv2.VideoWriter_fourcc(*'mp4v')
    out_path = os.path.join(output_folder, filename)

    fps = cap.get(cv2.CAP_PROP_FPS)
    w = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    h = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    out = cv2.VideoWriter(out_path, fourcc, fps, (w, h))

    while cap.isOpened():
        ret, frame = cap.read()
        if not ret:
            break
        masked_frame = apply_triangle_mask(frame, direction)
        out.write(masked_frame)

    cap.release()
    out.release()

# Process all matching files
for video_path in glob.glob(os.path.join(input_folder, "*.mp4")):
    filename = os.path.basename(video_path)
    if filename.startswith("cropped_left_M_V4"):
        process_video(video_path, direction='left')
    elif filename.startswith("cropped_right_M_V4"):
        process_video(video_path, direction='right')