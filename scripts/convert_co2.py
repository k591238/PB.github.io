import os
import glob
from PIL import Image

src_dir = "source/vividoDAC"
dst_dir = "assets/images/projects/co2"

os.makedirs(dst_dir, exist_ok=True)

# Find all JPG files
jpg_files = sorted(glob.glob(os.path.join(src_dir, "*.jpg")))

MAX_WIDTH = 1920

print(f"Found {len(jpg_files)} images.")

for i, filepath in enumerate(jpg_files, 1):
    try:
        with Image.open(filepath) as img:
            # Resize logic
            if img.width > MAX_WIDTH:
                ratio = MAX_WIDTH / float(img.width)
                new_height = int(float(img.height) * float(ratio))
                img = img.resize((MAX_WIDTH, new_height), Image.Resampling.LANCZOS)
            
            # The first image will be used as thumb and banner, others as work_XX
            if i == 1:
                # Save thumb/banner
                banner_path = os.path.join(dst_dir, "banner.webp")
                thumb_path = os.path.join(dst_dir, "thumb.webp")
                img.save(banner_path, "WEBP", quality=85)
                img.save(thumb_path, "WEBP", quality=85)
                print(f"Saved banner & thumb: {filepath}")
            
            # Save all as work_xx
            work_name = f"work_{i:02d}.webp"
            work_path = os.path.join(dst_dir, work_name)
            img.save(work_path, "WEBP", quality=85)
            print(f"Saved {work_name} from {os.path.basename(filepath)}")
    except Exception as e:
        print(f"Error processing {filepath}: {e}")

print("Done processing images.")
