import cv2
import numpy as np
import os

video_path = "/mmfs1/projects/brent.hulke/PhenotypeImages/Video/Output/bis_v4/ROI/cropped_left_B_V4_01-08_01-07.mp4"
output_image = "/mmfs1/projects/brent.hulke/PhenotypeImages/Video/Output/bis_v4/ROI/polygon_preview.jpg"

cap = cv2.VideoCapture(video_path)

# Grab the first frame
ret, frame = cap.read()
cap.release()

if not ret:
    raise ValueError("Could not read a frame from the video!")

h, w = frame.shape[:2]

# ---- POLYGON COORDINATES ----
# Adjust these until the strip lines up with your gap
pts = np.array([
    [540, 0],   # top-left
    [700, 0],   # top-right
    [580, h],   # bottom-right (pushed right)
    [220, h]    # bottom-left (pushed left)
], np.int32)


# Draw polygon on frame (green outline, 2px thick)
overlay = frame.copy()
cv2.polylines(overlay, [pts], isClosed=True, color=(0, 255, 0), thickness=2)

# Save result
cv2.imwrite(output_image, overlay)

print(f"Preview saved to {output_image}")

