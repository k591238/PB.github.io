import os
import glob
from PIL import Image

def process_e2_assets():
    source_dir = r"source\2026毛次空間"
    dest_base = r"assets\images\projects\e2"

    subfolders = ["Exhibition", "Exhibition_Documentation", "performance"]

    # Ensure dest folders exist
    os.makedirs(dest_base, exist_ok=True)
    for folder in subfolders:
        os.makedirs(os.path.join(dest_base, folder), exist_ok=True)

    print("=== Processing e2 Images ===")
    
    # Process each subfolder
    for folder in subfolders:
        folder_src = os.path.join(source_dir, folder)
        folder_dest = os.path.join(dest_base, folder)
        
        if not os.path.exists(folder_src):
            print(f"Directory {folder_src} does not exist. Skipping.")
            continue
            
        print(f"\nProcessing folder: {folder}")
        extensions = ['*.jpg', '*.JPG', '*.jpeg', '*.JPEG', '*.png', '*.PNG']
        image_paths = []
        for ext in extensions:
            image_paths.extend(glob.glob(os.path.join(folder_src, ext)))
            
        # Deduplicate paths (Windows case-insensitivity)
        image_paths = list(set(os.path.abspath(p) for p in image_paths))
        image_paths.sort()
        
        print(f"Found {len(image_paths)} unique images in {folder}.")
        
        for i, path in enumerate(image_paths, 1):
            filename = os.path.basename(path)
            base_name, _ = os.path.splitext(filename)
            dest_filename = f"{base_name}.webp"
            dest_path = os.path.join(folder_dest, dest_filename)
            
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
                    print(f"  [{i}/{len(image_paths)}] Saved: {dest_filename}")

                    # Special handling for main thumb/banner
                    # If this is 07_main.jpg in Exhibition
                    if folder == "Exhibition" and base_name == "07_main":
                        thumb_path = os.path.join(dest_base, "thumb.webp")
                        banner_path = os.path.join(dest_base, "banner.webp")
                        img.save(thumb_path, "WEBP", quality=80)
                        img.save(banner_path, "WEBP", quality=80)
                        print(f"  -> Created thumb.webp and banner.webp from {filename}")
                        
            except Exception as e:
                print(f"  Error processing {filename}: {e}")

if __name__ == "__main__":
    process_e2_assets()
    print("\nDone.")
