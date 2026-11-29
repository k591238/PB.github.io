import os
import shutil

try:
    from PIL import Image
    pillow_installed = True
except ImportError:
    pillow_installed = False

src_dir = r"source/2026桃科_自動販賣機"
dest_dir = r"assets/images/projects/co3"

if not os.path.exists(dest_dir):
    os.makedirs(dest_dir)
    print(f"Created directory: {dest_dir}")

# List all files
files = sorted([f for f in os.listdir(src_dir) if f.lower().endswith(('.jpg', '.jpeg', '.png'))])

print(f"Found {len(files)} image files in source.")

for idx, filename in enumerate(files, 1):
    src_path = os.path.join(src_dir, filename)
    dest_name = f"work_{idx:02d}.webp"
    dest_path = os.path.join(dest_dir, dest_name)
    
    if pillow_installed:
        try:
            with Image.open(src_path) as img:
                # Resize if extremely large (e.g. width > 1920)
                width, height = img.size
                if width > 1920:
                    ratio = 1920.0 / width
                    img = img.resize((1920, int(height * ratio)), Image.Resampling.LANCZOS)
                img.save(dest_path, "WEBP", quality=80)
                print(f"Converted {filename} -> {dest_name} (compressed WebP)")
        except Exception as e:
            print(f"Failed to convert {filename}: {e}")
            # Fallback to simple copy with webp extension (not recommended but preserves structure)
            shutil.copy2(src_path, os.path.join(dest_dir, f"work_{idx:02d}.jpg"))
            print(f"Fallback copied as JPG: {filename}")
    else:
        # If pillow is not installed, copy raw file and print warning
        dest_fallback = os.path.join(dest_dir, f"work_{idx:02d}.jpg")
        shutil.copy2(src_path, dest_fallback)
        print(f"Pillow not installed. Fallback copied raw JPG: {filename} -> work_{idx:02d}.jpg")

# Create thumb.webp and banner.webp (copy work_01.webp if exists, otherwise work_01.jpg)
work_01_webp = os.path.join(dest_dir, "work_01.webp")
work_01_jpg = os.path.join(dest_dir, "work_01.jpg")

thumb_path = os.path.join(dest_dir, "thumb.webp")
banner_path = os.path.join(dest_dir, "banner.webp")

if os.path.exists(work_01_webp):
    shutil.copy2(work_01_webp, thumb_path)
    shutil.copy2(work_01_webp, banner_path)
    print("Created thumb.webp and banner.webp from work_01.webp")
elif os.path.exists(work_01_jpg):
    # If fallback happened, copy the JPG to thumb.jpg and banner.jpg
    shutil.copy2(work_01_jpg, os.path.join(dest_dir, "thumb.jpg"))
    shutil.copy2(work_01_jpg, os.path.join(dest_dir, "banner.jpg"))
    print("Created thumb.jpg and banner.jpg from work_01.jpg (fallback)")
