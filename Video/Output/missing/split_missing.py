import ffmpeg
import os

input_dir = "/mmfs1/projects/brent.hulke/PhenotypeImages/Video/Output/missing/missing_videos"
output_dir = "/mmfs1/projects/brent.hulke/PhenotypeImages/Video/Output/missing/missing_crop"

os.makedirs(output_dir, exist_ok=True)

video_files = [f for f in os.listdir(input_dir) if f.endswith((".mp4", ".MP4"))]

for video in video_files:
    input_file = os.path.join(input_dir, video)
    
    probe = ffmpeg.probe(input_file)
    video_stream = next((stream for stream in probe['streams'] if stream['codec_type'] == 'video'), None)
    
    if not video_stream:
        print(f"Skipping [video]: Could not determine video dimensions.")
        continue
        
    width = int(video_stream['width'])
    height = int(video_stream['height'])
    half_width = width // 2
    
    left_output = os.path.join(output_dir, f"cropped_left_{video}")
    right_output = os.path.join(output_dir, f"cropped_right_{video}")
    
    ffmpeg.input(input_file).crop(0, 0, half_width, height).output(
        left_output, vcodec='libx264', crf=22
    ).overwrite_output().run()
    
    ffmpeg.input(input_file).crop(half_width, 0, half_width, height).output(
        right_output, vcodec='libx264', crf=22
    ).overwrite_output().run()
    
    print(f"Processed {video}: Left -> {left_output}, Right -> {right_output}")
    
print("All videos processed successfully.")