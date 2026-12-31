import os
import pandas as pd
import json

# Path to your folder with CSVs
folder_path = "/mmfs1/projects/brent.hulke/PhenotypeImages/Video/Output/pierre_ve/pve_2025final/pvenew/36cf8d1b-3b25-4228-9e3c-82ac91d0b965"

results = []

for filename in os.listdir(folder_path):
    if filename.endswith(".csv"):
        file_path = os.path.join(folder_path, filename)
        try:
            df = pd.read_csv(file_path)

            plant_ids = set()
            double_ids = set()

            # Loop through rows and parse only tracked_detections
            for row in df["byte_tracker"]:
                try:
                    data = json.loads(row)
                    preds = data.get("tracked_detections", {}).get("predictions", [])
                    for pred in preds:
                        tid = pred.get("tracker_id")
                        cls = pred.get("class")
                        if tid is not None and cls is not None:
                            if cls == "plants":
                                plant_ids.add(tid)
                            elif cls == "double":
                                double_ids.add(tid)
                except json.JSONDecodeError:
                    continue

            results.append({
                "file": filename,
                "unique_plant_count": len(plant_ids),
                "unique_double_count": len(double_ids)
            })

        except Exception as e:
            results.append({
                "file": filename,
                "unique_plant_count": "ERROR",
                "unique_double_count": "ERROR",
                "error": str(e)
            })

# Save results to summary CSV
results_df = pd.DataFrame(results)
summary_path = os.path.join(folder_path, "pve_final.csv")
results_df.to_csv(summary_path, index=False)

print(f"Summary saved to: {summary_path}")
print(results_df.sort_values(by="file").to_string(index=False))
