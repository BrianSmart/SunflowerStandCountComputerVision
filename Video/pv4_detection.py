import cv2
import os
import numpy as np
import csv
from roboflow import Roboflow
from scipy.spatial.distance import euclidean

INPUT_DIR = "/mmfs1/projects/brent.hulke/PhenotypeImages/Video/Output/pierre_v4/split_crop"
OUTPUT_DIR = "/mmfs1/projects/brent.hulke/PhenotypeImages/Video/Output/pierre_v4/annotated_pv4"
CONFIDENCE_THRESHOLD = 0.5
DISTANCE_THRESHOLD = 50

rf = Roboflow(api_key="YOUR_ROBOFLOW_API_KEY")
project = rf.workspace().project("stand-count-6ehcd")
model = project.version(9).model

csv_path = os.path.join(OUTPUT_DIR, "all_counts_bv4.csv")
with open(csv_path, mode='w', newline='') as file:
    writer = csv.writer(file)
    writer.writerow(["video_filename", "total_plants"])
    
    for filename in os.listdir(INPUT_DIR):
        if not filename.endswith(".mp4"):
            continue
            
        video_path = os.path.join(INPUT_DIR, filename)
        output_video_path = os.path.join(OUTPUT_DIR, f"annotated_{filename}")
        
        cap = cv2.VideoCapture(video_path)
        fps = cap.get(cv2.CAP_PROP_FPS)
        frame_width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        frame_height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        
        fourcc = cv2.VideoWriter_fourcc(*'mp4v')
        out = cv2.VideoWriter(output_video_path, fourcc, fps, (frame_width, frame_height))
        
        plant_centroids = []
        frame_count = 0
        
        def is_new_plant(center, existing_centroids, threshold):
            return all(euclidean(center, prev) >= threshold for prev in existing_centroids)
            
        while True:
            ret, frame = cap.read()
            if not ret:
                break
                
            frame_count += 1
            results = model.predict(frame, confidence=CONFIDENCE_THRESHOLD).json()["predictions"]
            
            current_centroids = []
            
            for pred in results:
                x, y, w, h = pred["x"], pred["y"], pred["width"], pred["height"]
                conf = pred["confidence"]
                class_name = pred["class"]
                
                center = (int(x), int(y))
                current_centroids.append(center)
                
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
                print(f"{filename} - Processed {frame_count} frames - unique plants so far: {len(plant_centroids)}")
                
        cap.release()
        out.release()
        
        writer.writerow([filename, len(plant_centroids)])
        print(f"Done with {filename} | Count: {len(plant_centroids)}")
        
print(f"All videos processed! Results saved to: {csv_path}")