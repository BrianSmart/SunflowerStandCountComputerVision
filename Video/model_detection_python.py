import os
import csv
import numpy as np
from inference import InferencePipeline
from inference.core.interfaces.stream.sinks import process_predictions
import cv2

# Set API Key
os.environ["ROBOFLOW_API_KEY"] = "YOUR_ROBOFLOW_API_KEY"

# Paths
video_folder = "/mmfs1/projects/brent.hulke/PhenotypeImages/Video/24_Bismarck/V4"
output_file = "/mmfs1/projects/brent.hulke/PhenotypeImages/Video/Output/bis_v4/plant_counts.csv"

# Load Roboflow Model
pipeline = InferencePipeline.init(
    model_id="stand-count-6ehcd/9",
)

# Function to detect plant count in each frame
def process_frame(predictions, frame_number, counts_per_frame):
    plant_count = sum(1 for pred in predictions if pred['class'] == "plants")
    counts_per_frame.append((frame_number, plant_count))

# Function to detect range transitions based on plant density
def detect_ranges(counts_per_frame, gap_threshold=5):
    ranges = []
    current_range = []
    
    for i, (_, count) in enumerate(counts_per_frame):
        if count > 0:
            current_range.append(count)
        elif len(current_range) > 0:
            if sum(current_range[-gap_threshold:]) == 0:  # Detect a gap
                ranges.append(sum(current_range))
                current_range = []
    
    if len(current_range) > 0:
        ranges.append(sum(current_range))
    
    return ranges

# Process all videos
results = []
for video_file in sorted(os.listdir(video_folder)):
    if video_file.endswith(".mp4"):
        video_path = os.path.join(video_folder, video_file)
        counts_per_frame = []
        
        # Get video duration (to split into two plots)
        cap = cv2.VideoCapture(video_path)
        total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        halfway_frame = total_frames // 2
        cap.release()
        
        # Run detection
        pipeline.video_reference = video_path
        pipeline.on_prediction = lambda preds, frame_num: process_frame(preds, frame_num, counts_per_frame)
        pipeline.start()
        pipeline.join()
        
        # Split frames into two plots
        plot_1_counts = [c for f, c in counts_per_frame if f < halfway_frame]
        plot_2_counts = [c for f, c in counts_per_frame if f >= halfway_frame]
        
        # Identify plant count per range within each plot
        plot_1_ranges = detect_ranges([(i, c) for i, c in enumerate(plot_1_counts)])
        plot_2_ranges = detect_ranges([(i, c) for i, c in enumerate(plot_2_counts)])
        
        # Store results
        results.append([video_file] + plot_1_ranges + plot_2_ranges)

# Save results to CSV
with open(output_file, "w", newline="") as f:
    writer = csv.writer(f)
    writer.writerow(["Video File", "Plot 1 - Range 1", "Plot 1 - Range 2", "Plot 2 - Range 1", "Plot 2 - Range 2"])
    writer.writerows(results)

print("Processing complete. Results saved to:", output_file)
