import cv2
import os
import glob
import numpy as np

input_folder = "/mmfs1/projects/brent.hulke/PhenotypeImages/Video/Output/bis_v4/missing_ROI"
output_folder = "/mmfs1/projects/brent.hulke/PhenotypeImages/Video/Output/bis_v4/center_ROI"

os.makedirs(output_folder, exist_ok=True)

def apply_trapezoid_mask(frame, direction):
    h, w = frame.shape[:2]
    
    if direction == 'left':
        pts = np.array([
            [540, 0],
            [700, 0],
            [580, h],
            [220, h]
        ], np.int32)
    else:
        pts = np.array([
            [w-700, 0],
            [w-540, 0],
            [w-220, h],
            [w-580, h]
        ], np.int32)
    
    mask = np.full((h, w), 255, dtype=np.uint8)    
    cv2.fillPoly(mask, [pts], 0)
    
    return cv2.bitwise_and(frame, frame, mask=mask)
    
def process_video(video_path, direction):
    filename = os.path.basename(video_path)
    cap = cv2.VideoCapture(video_path)
    
    fourcc = cv2.VideoWriter_fourcc(*'mp4v')
    out_path = os.path.join(output_folder, f"middle_{filename}")
    
    fps = cap.get(cv2.CAP_PROP_FPS)
    w = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    h = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    out = cv2.VideoWriter(out_path, fourcc, fps, (w, h))
    
    while cap.isOpened():
        ret, frame = cap.read()
        if not ret:
            break
        masked_frame = apply_trapezoid_mask(frame, direction)
        out.write(masked_frame)
        
    cap.release()
    out.release()
    
for video_path in glob.glob(os.path.join(input_folder, "*.mp4")):
    filename = os.path.basename(video_path)
    if filename.startswith("cropped_left_B_V4"):
        process_video(video_path, direction='left')
    elif filename.startswith("cropped_right_B_V4"):
        process_video(video_path, direction='right')