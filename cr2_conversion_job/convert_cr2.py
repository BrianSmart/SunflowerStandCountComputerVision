import rawpy
from PIL import Image
import os
import sys
import numpy as np

def convert_cr2_to_jpg(cr2_path, jpg_path):
    with rawpy.imread(cr2_path) as raw:
        rgb = raw.postprocess(use_camera_wb=True, half_size=False, no_auto_bright=False, output_bps=16)
    
    # Convert to 8-bit color depth
    rgb_8bit = (rgb / 256).astype(np.uint8)
    
    # Save as JPEG using Pillow
    img = Image.fromarray(rgb_8bit)
    img.save(jpg_path, quality=100, subsampling=0)
    
    # Copy EXIF data
    with Image.open(cr2_path) as img_cr2:
        exif = img_cr2.info.get('exif', b'')
    
    with Image.open(jpg_path) as img_jpg:
        img_jpg.save(jpg_path, exif=exif, quality=100, subsampling=0)

if __name__ == "__main__":
    cr2_path = sys.argv[1]
    jpg_path = cr2_path.rsplit('.', 1)[0] + '.JPG'
    convert_cr2_to_jpg(cr2_path, jpg_path)
    print(f"Converted: {cr2_path}")