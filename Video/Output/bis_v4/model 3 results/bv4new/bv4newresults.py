import os
import json
import csv

# Folder containing JSONL files
folder_path = "/mmfs1/projects/brent.hulke/PhenotypeImages/Video/Output/bis_v4/bv4_2025final/bv4new/bv4"
output_csv = "unique_counts_per_file.csv"

results = []

# Loop through all JSONL files
for filename in os.listdir(folder_path):
    if not filename.endswith(".jsonl"):
        continue

    file_path = os.path.join(folder_path, filename)
    unique_plants = set()
    unique_doubles = set()

    with open(file_path, "r") as f:
        for line_num, line in enumerate(f, 1):
            line = line.strip()
            if not line:
                continue
            try:
                data = json.loads(line)
            except json.JSONDecodeError:
                print(f"Skipping invalid JSON in {filename} on line {line_num}")
                continue

            # Use new_instances from byte_tracker to get unique objects
            new_instances = data.get("byte_tracker", {}).get("new_instances", {}).get("predictions", [])
            for pred in new_instances:
                class_name = pred.get("class")
                detection_id = pred.get("detection_id")
                if class_name == "plants":
                    unique_plants.add(detection_id)
                elif class_name == "double":
                    unique_doubles.add(detection_id)

    # Save totals for this file
    results.append({
        "file": filename,
        "plants": len(unique_plants),
        "doubles": len(unique_doubles)
    })

# Write results to CSV
with open(output_csv, "w", newline="") as csvfile:
    fieldnames = ["file", "plants", "doubles"]
    writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
    
    writer.writeheader()
    for row in results:
        writer.writerow(row)

print(f"Unique counts for all files saved to {output_csv}")





