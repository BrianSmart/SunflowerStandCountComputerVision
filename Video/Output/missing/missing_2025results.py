import os
import pandas as pd
import json

folder_path = "/mmfs1/projects/brent.hulke/PhenotypeImages/Video/Output/missing/missing_2025results"

results = []

for filename in os.listdir(folder_path):
    if filename.endswith(".csv"):
        file_path = os.path.join(folder_path, filename)
        try:
            df = pd.read_csv(file_path)
            df["byte_tracker_parsed"] = df["byte_tracker"].apply(json.loads)

            plant_ids = set()
            double_ids = set()

            for row in df["byte_tracker_parsed"]:
                all_preds = []
                for section in ["tracked_detections", "new_instances", "already_seen_instances"]:
                    preds = row.get(section, {}).get("predictions", [])
                    all_preds.extend(preds)

                for pred in all_preds:
                    tid = pred.get("tracker_id")
                    cls = pred.get("class")
                    if tid is not None and cls is not None:
                        if cls == "plants":
                            plant_ids.add(tid)
                        elif cls == "double":
                            double_ids.add(tid)

            results.append({
                "file": filename,
                "unique_plant_count": len(plant_ids),
                "unique_double_count": len(double_ids),
                "frame_count": len(df)
            })

        except Exception as e:
            results.append({
                "file": filename,
                "unique_plant_count": "ERROR",
                "unique_double_count": "ERROR",
                "frame_count": "ERROR",
                "error": str(e)
            })

results_df = pd.DataFrame(results)

summary_path = os.path.join(folder_path, "plant_counts_summary2025.csv")
results_df.to_csv(summary_path, index=False)

print(f"Summary saved to: {summary_path}")
print(results_df.sort_values(by="file").to_string(index=False))