# Sunflower Stand Count Computer Vision

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25846252.svg)](https://doi.org/10.5281/zenodo.25846252)

Code for:

> **A computer vision framework for early-stage sunflower stand count estimation**
> Emily M. DeValk, Billy G. Ram, Xin Sun, and Brent S. Hulke
> Submitted to *Agronomy Journal*.

## Overview

Stand count at early growth stages matters for sunflower (*Helianthus annuus*) breeding and
production, but counting plants by hand is slow. This study trained object detection models
to count sunflower seedlings at vegetative emergence (VE) and at four true leaves (V4), then
deployed them on tractor-mounted video of USDA-ARS yield trial plots.

Still images were taken in 2024 at Bismarck, North Dakota; Moorhead, Minnesota; and Pierre,
South Dakota, and in 2025 at Bismarck and Moorhead. Video was recorded in 2024 at all three
fields. Images were annotated and models were trained and deployed in Roboflow (v1.1.54).

This repository holds the Python scripts and PBS job files used to prepare the images and
video and to pull plant counts from the model output. The folder layout is the one used on
the NDSU CCAST cluster.

## Repository layout

Field codes: B/bis = Bismarck, M/moor = Moorhead, P/pierre = Pierre.

| Folder | What it does |
|---|---|
| `cr2_conversion_job/` | Converts the 2024 camera RAW (CR2) images to JPEG. `cr2_files.txt` lists the files converted. |
| `25_Bismarck/`, `25_Moorhead/` | `convert.py` converts the 2025 CR2 images to JPEG; `upload.py` imports the JPEGs into Roboflow. |
| `Video/split videos/` | Crops each field video (two plots wide) into left and right videos of one plot each. |
| `Video/Output/<field>_<stage>/` | Masks and count extraction for one field and growth stage (see below). |
| `Video/Output/missing/`, `Video/Output/missing2025/` | The same steps rerun for videos missed in the first pass. |
| `Video/` | Earlier detection scripts that ran a hosted Roboflow model frame by frame. Kept for the record; the counts in the paper come from Roboflow batch processing. |
| `videos to use in deployment/` | `plotonly.py` renames each cropped video to its plot position. |

Inside each `Video/Output/<field>_<stage>/` folder:

- `*roi.py` blacks out a corner triangle so plants in the adjacent range are not counted.
- `*_center_ROI.py` blacks out the area between the two rows.
- `*_2025results.py` pulls detections from the model 2 output files.
- `model 3 results/*final.py` counts unique tracked single and double plants from the model 3
  output files.
- `*newresults.py` does the same for model 4 (model 3 with changed byte tracker settings).

Total plants per plot is singles plus two times doubles.

## Before running

- File paths are hard-coded to the CCAST project folder and need editing.
- Set your own Roboflow API key where the scripts say `YOUR_ROBOFLOW_API_KEY`.
- `.pbs` files are PBS job scripts written for CCAST and load a personal conda environment.
- Python packages used: `opencv-python`, `numpy`, `pandas`, `ffmpeg-python`, `rawpy`,
  `Pillow`, `scipy`, `roboflow`.

## Data

Model counts per plot and the COCO annotation files are in the Ag Data Commons collection
for this paper. Still images and field videos are too large to host and are available upon
request from Brent S. Hulke (brent.hulke@colorado.edu).

## License

MIT. See `LICENSE`.
