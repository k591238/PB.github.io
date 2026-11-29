import os
import glob
import shutil
import subprocess
from PIL import Image

def process_p3_assets():
    source_dir = r"source\2023FVL"
    img_dest_dir = r"assets\images\projects\p3"
    vid_dest_dir = r"assets\videos\projects\p3"

    # Ensure destination directories exist
    os.makedirs(img_dest_dir, exist_ok=True)
    os.makedirs(vid_dest_dir, exist_ok=True)

    print("=== Processing Images ===")
    # 1. Gather all images (.jpg, .png)
    extensions = ['*.jpg', '*.JPG', '*.jpeg', '*.JPEG', '*.png', '*.PNG']
    image_paths = []
    for ext in extensions:
        image_paths.extend(glob.glob(os.path.join(source_dir, ext)))
    
    # Sort paths alphabetically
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

                    # First image also serves as thumb and banner
                    if i == 1:
                        thumb_path = os.path.join(img_dest_dir, "thumb.webp")
                        banner_path = os.path.join(img_dest_dir, "banner.webp")
                        img.save(thumb_path, "WEBP", quality=80)
                        img.save(banner_path, "WEBP", quality=80)
                        print(f"  -> Created thumb.webp and banner.webp from {filename}")

            except Exception as e:
                print(f"  Error processing image {filename}: {e}")

    print("\n=== Processing Videos ===")
    # 2. Gather all videos (.mov)
    video_paths = glob.glob(os.path.join(source_dir, '*.mov'))
    video_paths.extend(glob.glob(os.path.join(source_dir, '*.MOV')))
    video_paths.sort()

    has_ffmpeg = shutil.which('ffmpeg') is not None
    if not has_ffmpeg:
        print("  [Warning] ffmpeg not found in system PATH. Original videos will be copied directly instead of compressed.")

    for path in video_paths:
        filename = os.path.basename(path)
        base_name, _ = os.path.splitext(filename)
        dest_filename = f"{base_name}.mp4"
        dest_path = os.path.join(vid_dest_dir, dest_filename)
        
        file_size_mb = os.path.getsize(path) / (1024 * 1024)
        print(f"  Processing video: {filename} ({file_size_mb:.2f} MB)...")
        
        if has_ffmpeg:
            # Compress to mp4 using libx264
            cmd = [
                'ffmpeg', '-y', '-i', path,
                '-vcodec', 'libx264', '-crf', '30',
                '-preset', 'fast',
                '-vf', "scale='min(1280,iw)':-2",
                '-acodec', 'aac', '-b:a', '96k',
                dest_path
            ]
            try:
                subprocess.run(cmd, check=True)
                print(f"  -> Compressed and saved to {dest_filename}")
            except subprocess.CalledProcessError as e:
                print(f"  -> Compression failed for {filename}. Copying original instead.")
                dest_path_mov = os.path.join(vid_dest_dir, filename)
                shutil.copy2(path, dest_path_mov)
        else:
            # Copy original MOV directly
            dest_path_mov = os.path.join(vid_dest_dir, filename)
            shutil.copy2(path, dest_path_mov)
            print(f"  -> Copied original MOV to {filename}")

if __name__ == "__main__":
    process_p3_assets()
    print("\nDone.")
