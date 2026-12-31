import os
import shutil

src_dir = "/mmfs1/projects/brent.hulke/PhenotypeImages/videos to use in deployment/Bismarck V4 videos"
dst_dir = os.path.join(src_dir, "plot only")

os.makedirs(dst_dir, exist_ok=True)

for filename in os.listdir(src_dir):
    if not filename.lower().endswith(".mp4"):
        continue

    filepath = os.path.join(src_dir, filename)

    parts = filename.replace(".mp4", "").split("_")

    if len(parts) < 2:
        print(f"Skipping unrecognized filename: {filename}")
        continue

    plot1 = parts[-2]
    plot2 = parts[-1]

    if "left" in filename.lower():
        plot = plot1
    elif "right" in filename.lower():
        plot = plot2
    else:
        print(f"Skipping (no left/right): {filename}")
        continue

    new_filename = f"{plot}.mp4"
    dst_path = os.path.join(dst_dir, new_filename)

    if os.path.exists(dst_path):
        print(f"Already exists, skipping: {new_filename}")
        continue

    shutil.copy2(filepath, dst_path)
    print(f"Saved: {new_filename}")

print("Done.")


