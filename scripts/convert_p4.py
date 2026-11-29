import os
import glob
# pyrefly: ignore [missing-import]
from PIL import Image

def process_p4_assets():
    source_dir = r"source\歌劇院"
    img_dest_dir = r"assets\images\projects\p4"

    # Ensure destination directory exists
    os.makedirs(img_dest_dir, exist_ok=True)

    print("=== Processing Images for p4 ===")
    # Gather all images (.jpg, .jpeg)
    extensions = ['*.jpg', '*.JPG', '*.jpeg', '*.JPEG', '*.png', '*.PNG']
    image_paths = []
    for ext in extensions:
        image_paths.extend(glob.glob(os.path.join(source_dir, ext)))
    
    # Deduplicate paths since Windows is case-insensitive
    image_paths = list(set(os.path.realpath(p) for p in image_paths))
    # Sort paths alphabetically so order is deterministic
    image_paths.sort()

    if not image_paths:
        print(f"No images found in {source_dir}")
        return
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
                    elif img.mode == "RGBA":
                        img = img.convert("RGB") # Convert to RGB to drop alpha for JPEG-style compatibility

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

if __name__ == "__main__":
    process_p4_assets()
    print("\nDone.")
