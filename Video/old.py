import os
import supervision as sv
from inference import get_model
import cv2
import numpy as np
import csv
import roboflow

input_folder = "/mmfs1/projects/brent.hulke/PhenotypeImages/Video/24_Bismarck/V4"
output_folder = "/mmfs1/projects/brent.hulke/PhenotypeImages/Video/Output/bis_v4"
csv_output_path = os.path.join(output_folder, "detection_counts.csv")

print("Initializing Roboflow...")
rf = roboflow.Roboflow(api_key="YOUR_ROBOFLOW_API_KEY")
project = rf.workspace().project("stand-count-6ehcd")
model = project.version(9).model

print("Creating CSV file with headers...")
with open(csv_output_path, "w", newline="") as csv_file:
    csv_writer = csv.writer(csv_file)
    csv_writer.writerow(["Video", "Range ID", "Total Left Plot Count", "Total Right Plot Count"])
    
def slicer_callback(slice: np.ndarray) -> sv.Detections:
    try:
        result = model.infer(slice)[0]
        detections = sv.Detections.from_inference(result)
        return detections
    except Exception as e:
        print("Error in slicer_callback:", e)
        raise
        
slicer = sv.InferenceSlicer(
    callback=slicer_callback,
    slice_wh=(512, 512),
    overlap_ratio_wh=None,
    overlap_wh=(0.4, 0.4)
)

print("Starting to process videos in:", input_folder)
for video_file in os.listdir(input_folder):
    if not video_file.endswith(('.mp4', '.avi', '.mov')):
        continue
    print(f"Processing video: {video_file}")
    video_path = os.path.join(input_folder, video_file)
    output_video_path = os.path.join(output_folder, f"annotated_{video_file}")
     
    cap = cv2.VideoCapture(video_path)
    if not cap.isOpened():
        print(f"Failed to open video: {video_path}")
        continue
        
    frame_width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    frame_height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    fps = int(cap.get(cv2.CAP_PROP_FPS))
    fourcc = cv2.VideoWriter_fourcc(*"mp4v")
    out = cv2.VideoWriter(output_video_path, fourcc, fps, (frame_width, frame_height))
    
    frame_number = 0
    range_id = 1
    total_left_count = 0
    total_right_count = 0
    previous_density = None
    density_threshold = 0.4
    
    while cap.isOpened():
        ret, frame = cap.read()
        if not ret:
            break
        mid_x = frame_width // 2
        left_plot = frame[:, :mid_x]
        right_plot = frame[:, mid_x:]
        try:
            left_detections = slicer(left_plot)
            right_detections = slicer(right_plot)
        except Exception as e:
            print(f"Error during inference on frame {frame_number} of {video_file}: {e}")
            break
            
        left_count = len(left_detections.xyxy)
        right_count = len(right_detections.xyxy)
        left_density = left_count / (mid_x * frame_height)
        right_density = right_count / (mid_x * frame_height)
        
        if previous_density is not None:
            left_density_change = abs(left_density - previous_density[0])
            right_density_change = abs(right_density - previous_density[1])
            if left_density_change > density_threshold or right_density_change > density_threshold:
                with open(csv_output_path, "a", newline="") as csv_file:
                    csv_writer = csv.writer(csv_file)
                    csv_writer.writerow([video_file, range_id, total_left_count, total_right_count])
                range_id += 1
                total_left_count = 0
                total_right_count = 0
        previous_density = (left_density, right_density)
        total_left_count += left_count
        total_right_count += right_count
        
        left_annotated = sv.BoundingBoxAnnotator().annotate(scene=left_plot.copy(), detections=left_detections)
        right_annotated = sv.BoundingBoxAnnotator().annotate(scene=right_plot.copy(), detections=right_detections)
        annotated_frame = np.hstack((left_annotated, right_annotated))
        cv2.putText(annotated_frame, f"Left: {left_count}", (50, 50), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
        cv2.putText(annotated_frame, f"Right: {right_count}", (mid_x + 50, 50), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
        out.write(annotated_frame)
        frame_number += 1
        
    with open(csv_output_path, "a", newline="") as csv_file:
        csv_writer = csv.writer(csv_file)
        csv_writer.writerow([video_file, range_id, total_left_count, total_right_count])
    cap.release()
    out.release()
    print(f"Finished processing video: {video_file}")
    
print("Processing complete. Output videos and CSV saved.")