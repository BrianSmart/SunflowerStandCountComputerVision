import rawpy
import imageio
import os
from pathlib import Path

def convert_cr2_to_jpg(input_folder, output_folder):
    input_path = Path(input_folder)
    output_path = Path(output_folder)
    output_path.mkdir(parents=True, exist_ok=True)

    cr2_files = list(input_path.glob("*.CR2"))
    if not cr2_files:
        print("No CR2 files found in", input_folder)
        return

    for cr2_file in cr2_files:
        output_file = output_path / (cr2_file.stem + ".JPG")
        print(f"Converting {cr2_file.name} -> {output_file.name}")

        with rawpy.imread(str(cr2_file)) as raw:
            rgb = raw.postprocess()

        imageio.imwrite(str(output_file), rgb)

    print(f"Conversion complete. Saved {len(cr2_files)} JPGs to {output_folder}.")

if __name__ == "__main__":
    input_folder = "/mmfs1/projects/brent.hulke/PhenotypeImages/25_Moorhead/V4_6.18"
    output_folder = "/mmfs1/projects/brent.hulke/PhenotypeImages/25_Moorhead/V4_jpg"
    convert_cr2_to_jpg(input_folder, output_folder)

