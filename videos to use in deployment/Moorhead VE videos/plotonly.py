import os
import shutil

src_dir = "/mmfs1/projects/brent.hulke/PhenotypeImages/videos to use in deployment/Moorhead VE videos"
dst_dir = os.path.join(src_dir, "plot only")

os.makedirs(dst_dir, exist_ok=True)

def normalize_plot(plot):
    """
    Convert plot strings like '1-2' or '01-2' to '01-02'
    """
    try:
        a, b = plot.split("-")
        return f"{int(a):02d}-{int(b):02d}"
    except ValueError:
        return plot  # leave unchanged if unexpected format

for filename in os.listdir(src_dir):
    if not filename.lower().endswith(".mp4"):
        continue

    filepath = os.path.join(src_dir, filename)

    parts = filename.replace(".mp4", "").split("_")
    if len(parts) < 2:
        print(f"Skipping unrecognized filename: {filename}")
        continue

    plot1 = normalize_plot(parts[-2])
    plot2 = normalize_plot(parts[-1])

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

