import os
import csv
import roboflow
import cv2
import time

video_dir = "/mmfs1/projects/brent.hulke/PhenotypeImages/Video/Output/bis_v4/split_videos"
output_csv = "/mmfs1/projects/brent.hulke/PhenotypeImages/Video/Output/bis_v4/plant_counts.csv"

MODEL_ID = "stand-count-6ehcd"
MODEL_VERSION = 9
CLASS_NAME = "plants"
CONFIDENCE_THRESHOLD = 30
OVERLAP_THRESHOLD = 50
GAP_DECREASE_RATIO = 0.7

rf = roboflow.Roboflow(api_key="YOUR_ROBOFLOW_API_KEY")
model = rf.workspace().project(MODEL_ID).version(MODEL_VERSION).model

video_files = [f for f in os.listdir(video_dir) if f.endswith((".mp4", ".MP4"))]

csv_data = [["Video Name", "Plot Number", "Start Time (s)", "End Time (s)", "Total Plant Count"]]

for video in video_files:
    try:
        video_path = os.path.join(video_dir, video)
        cap = cv2.VideoCapture(video_path)
        fps = cap.get(cv2.CAP_PROP_FPS) or 30
        
        frame_count = 0
        plot_number = 1
        total_plants = 0
        plot_start_time = 0
        last_counts = []
        gap_detected = False
        prev_avg_count = None
        
        print(f"Processing {video}...")
    
        while cap.isOpened():
            ret, frame = cap.read()
            if not ret:
                break
                
            current_time = cap.get(cv2.CAP_PROP_POS_MSEC) / 1000
            frame_path = f"/tmp/temp_frame.jpg"
            cv2.imwrite(frame_path, frame)
        
            predictions = model.predict(frame_path, confidence=CONFIDENCE_THRESHOLD, overlap=OVERLAP_THRESHOLD).json()
            frame_plant_count = sum(1 for obj in predictions["predictions"] if obj["class"] == CLASS_NAME)
        
            last_counts.append(frame_plant_count)
            if len(last_counts) > 5:
                last_counts.pop(0)
                avg_count = sum(last_counts) / len(last_counts)
            else:
                avg_count = sum(last_counts) / max(1, len(last_counts))
                
            if prev_avg_count is not None and avg_count < prev_avg_count * GAP_DECREASE_RATIO:
                if not gap_detected:
                    csv_data.append([video, plot_number, plot_start_time, current_time, total_plants])
                    print(f"Plot {plot_number} in {video}: {total_plants} plants (from {plot_start_time:.2f}s to {current_time:.2f}s)")
                    plot_number += 1
                    total_plants = 0
                    plot_start_time = current_time
                    gap_detected = True
            else:
                total_plants += frame_plant_count
                gap_detected = False
                
            prev_avg_count = avg_count
            frame_count += 1
        
        cap.release()
        csv_data.append([video, plot_number, plot_start_time, current_time, total_plants])
        print(f"Plot {plot_number} in {video}: {total_plants} plants (from {plot_start_time:.2f}s to {current_time:.2f}s)")
        
    except Exception as e:
        print(f"Error processing {video}: {e}")
        
with open(output_csv, "w", newline="") as f:
    writer = csv.writer(f)
    writer.writerows(csv_data)
    
print(f"Results saved to {output_csv}")
