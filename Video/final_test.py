import cv2
import os
import numpy as np
import csv
from roboflow import Roboflow
from scipy.spatial.distance import euclidean

VIDEO_PATH = "/mmfs1/projects/brent.hulke/PhenotypeImages/Video/Output/moor_v4/split_crop/cropped_left_M_V4_37-4_37-3.mp4"
OUTPUT_VIDEO = "annotated_output_final3.mp4"
OUTPUT_CSV = "range_counts_final3.csv"
VIDEO_FILENAME = os.path.basename(VIDEO_PATH)
CONFIDENCE_THRESHOLD = 0.5
DISTANCE_THRESHOLD = 50

rf = Roboflow(api_key="YOUR_ROBOFLOW_API_KEY")
project = rf.workspace().project("stand-count-6ehcd")
model = project.version(9).model

cap = cv2.VideoCapture(VIDEO_PATH)
fps = cap.get(cv2.CAP_PROP_FPS)
frame_width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
frame_height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))

fourcc = cv2.VideoWriter_fourcc(*'mp4v')
out = cv2.VideoWriter(OUTPUT_VIDEO, fourcc, fps, (frame_width, frame_height))

frame_count = 0
plant_centroids = []

def is_new_plant(center, existing_centroids, threshold):
    for prev in existing_centroids:
        if euclidean(center, prev) < threshold:
            return False
    return True

while True:
    ret, frame = cap.read()
    if not ret:
        break
    
    frame_count += 1
    results = model.predict(frame, confidence=CONFIDENCE_THRESHOLD).json()["predictions"]

    current_centroids = []

    for pred in results:
        x, y, w, h = pred["x"], pred["y"], pred["width"], pred["height"]
        center = (int(x), int(y))
        current_centroids.append(center)
        
        class_name = pred["class"]
        conf = pred["confidence"]

        x1, y1 = int(x - w / 2), int(y - h / 2)
        x2, y2 = int(x + w / 2), int(y + h / 2)
        cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 255, 0), 2)
        cv2.putText(frame, f"{class_name} ({conf:.2f})", (x1, y1 - 5),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)

    for center in current_centroids:
        if is_new_plant(center, plant_centroids, DISTANCE_THRESHOLD):
            plant_centroids.append(center)
            
    out.write(frame)
    
    if frame_count % 50 == 0:
        print(f"Processed {frame_count} frames - unique plants so far: {len(plant_centroids)}")

cap.release()
out.release()

with open(OUTPUT_CSV, mode='w', newline='') as file:
    writer = csv.writer(file)
    writer.writerow(["video_filename", "total_plants"])
    writer.writerow([VIDEO_FILENAME, len(plant_centroids)])

print(f"DOne! Total unique plants in {VIDEO_FILENAME}: {len(plant_centroids)}")
print(f"Annotated video saved to: {OUTPUT_VIDEO}")
print(f"Range counts saved to: {OUTPUT_CSV}")
