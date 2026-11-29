import os
import glob
import shutil
import subprocess
from PIL import Image

def process_co1_assets():
    source_dir = r"source\翼手龍摩天劇院"
    img_dest_dir = r"assets\images\projects\co1"
    vid_dest_dir = r"assets\videos\projects\co1"

    # Ensure destination directories exist
    os.makedirs(img_dest_dir, exist_ok=True)
    os.makedirs(vid_dest_dir, exist_ok=True)

    print("=== Processing Images ===")
    # 1. Gather all images (.jpg, .jpeg, .png)
    extensions = ['*.jpg', '*.JPG', '*.jpeg', '*.JPEG', '*.png', '*.PNG']
    image_paths = []
    for ext in extensions:
        image_paths.extend(glob.glob(os.path.join(source_dir, ext)))
    
    # Sort paths alphabetically so order is deterministic
    image_paths.sort()

    if not image_paths:
        print(f"No images found in {source_dir}")
    else:
        print(f"Found {len(image_paths)} images to process.")
        for i, path in enumerate(image_paths, 1):
            filename = os.path.basename(path)
            dest_filename = f"work_{i:02d}.webp"
            dest_path = os.path.join(img_dest_dir, dest_filename)

            try:
                with Image.open(path) as img:
                    # Preserve transparency for RGBA, or convert CMYK/P appropriately
                    if img.mode in ("P", "CMYK"):
                         img = img.convert("RGBA" if img.mode == "P" else "RGB")

                    # Resize preserving aspect ratio (max 1920)
                    max_size = 1920
                    width, height = img.size
                    if max(width, height) > max_size:
                        if width > height:
                            new_width = max_size
                            new_height = int(max_size * height / width)
                        else:
                            new_height = max_size
                            new_width = int(max_size * width / height)
                        img = img.resize((new_width, new_height), Image.Resampling.LANCZOS)
                    
                    # Save as WebP
                    img.save(dest_path, "WEBP", quality=80)
                    print(f"  [{i}/{len(image_paths)}] Saved image: {dest_filename}")

                    # If this is the first image, create thumb and banner copies
                    if i == 1:
                        thumb_path = os.path.join(img_dest_dir, "thumb.webp")
                        banner_path = os.path.join(img_dest_dir, "banner.webp")
                        img.save(thumb_path, "WEBP", quality=80)
                        img.save(banner_path, "WEBP", quality=80)
                        print(f"  -> Created thumb.webp and banner.webp from {filename}")

            except Exception as e:
                print(f"  Error processing {filename}: {e}")

    print("\n=== Processing Videos ===")
    # 2. Gather all videos (.mp4)
    video_paths = glob.glob(os.path.join(source_dir, '*.mp4'))
    video_paths.extend(glob.glob(os.path.join(source_dir, '*.MP4')))
    
    has_ffmpeg = shutil.which('ffmpeg') is not None
    if not has_ffmpeg:
        print("  [Warning] ffmpeg not found in system PATH. Original videos will be copied directly instead of compressed.")

    for path in video_paths:
        filename = os.path.basename(path)
        dest_path = os.path.join(vid_dest_dir, filename)
        
        # Skip files larger than 1.5 GB
        file_size_mb = os.path.getsize(path) / (1024 * 1024)
        if file_size_mb > 1500:
            print(f"  Skipping extremely large video file: {filename} ({file_size_mb:.2f} MB)")
            continue

        print(f"  Processing video: {filename} ({file_size_mb:.2f} MB)...")
        if has_ffmpeg:
            # Compress using ffmpeg: H.264, reduced quality CRF 30, scale down to 720p height if larger
            cmd = [
                'ffmpeg', '-y', '-i', path,
                '-vcodec', 'libx264', '-crf', '35',
                '-preset', 'fast',
                '-vf', "scale='min(800,iw)':-2",
                '-acodec', 'aac', '-b:a', '96k',
                dest_path
            ]
            try:
                subprocess.run(cmd, check=True)
                print(f"  -> Successfully compressed and saved to {dest_path}")
            except subprocess.CalledProcessError as e:
                print(f"  -> Compression failed for {filename}. Copying original instead.")
                shutil.copy2(path, dest_path)
        else:
            # Just copy the video if ffmpeg missing
            shutil.copy2(path, dest_path)
            print(f"  -> Copied to {dest_path}")

if __name__ == "__main__":
    process_co1_assets()
    print("\nDone. You can now reload the webpage.")
