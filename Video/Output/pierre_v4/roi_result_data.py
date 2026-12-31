import os
import pandas as pd
import json

folder_path = "/mmfs1/projects/brent.hulke/PhenotypeImages/Video/Output/pierre_v4/ROI_results"

results = []

for filename in os.listdir(folder_path):
    if filename.endswith(".csv"):
        file_path = os.path.join(folder_path, filename)
        try:
            df = pd.read_csv(file_path)
            df["byte_tracker_parsed"] = df["byte_tracker"].apply(json.loads)
            tracker_ids = []

            for row in df["byte_tracker_parsed"]:
                preds = row.get("tracked_detections", {}).get("predictions", [])
                for pred in preds:
                    tid = pred.get("tracker_id")
                    if tid is not None:
                        tracker_ids.append(tid)

            unique_ids = set(tracker_ids)
            results.append({
                "file": filename,
                "unique_plant_count": len(unique_ids),
                "frame_count": len(df)
            })

        except Exception as e:
            results.append({
                "file": filename,
                "unique_plant_count": "ERROR",
                "frame_count": "ERROR",
                "error": str(e)
            })

results_df = pd.DataFrame(results)

summary_path = os.path.join(folder_path, "plant_counts_summary.csv")
results_df.to_csv(summary_path, index=False)

print(f"Summary saved to: {summary_path}")
print(results_df.sort_values(by="file").to_string(index=False))