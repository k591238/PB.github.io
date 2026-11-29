import os
import glob
from PIL import Image

def compress_images(source_dir, dest_dir, max_size=1920, quality=80):
    if not os.path.exists(dest_dir):
        os.makedirs(dest_dir)
        print(f"Created directory: {dest_dir}")

    # find all jpg files
    search_pattern = os.path.join(source_dir, '*.jpg')
    image_paths = glob.glob(search_pattern)
    image_paths.extend(glob.glob(os.path.join(source_dir, '*.JPG')))
    image_paths.extend(glob.glob(os.path.join(source_dir, '*.jpeg')))
    image_paths.extend(glob.glob(os.path.join(source_dir, '*.JPEG')))

    if not image_paths:
        print(f"No JPEG images found in {source_dir}")
        return

    print(f"Found {len(image_paths)} images to process.")

    for path in image_paths:
        filename = os.path.basename(path)
        name, _ = os.path.splitext(filename)
        dest_filename = f"{name}.webp"
        dest_path = os.path.join(dest_dir, dest_filename)

        try:
            with Image.open(path) as img:
                # Convert to RGB mode if necessary (e.g., from CMYK or RGBA)
                if img.mode in ("RGBA", "P", "CMYK"):
                     img = img.convert("RGB")

                # Calculate aspect ratio
                width, height = img.size
                if max(width, height) > max_size:
                    if width > height:
                        new_width = max_size
                        new_height = int(max_size * height / width)
                    else:
                        new_height = max_size
                        new_width = int(max_size * width / height)
                    
                    # Resize using high quality resampling
                    img = img.resize((new_width, new_height), Image.Resampling.LANCZOS)
                
                # Save with optimized settings (WebP)
                img.save(dest_path, "WEBP", quality=quality)
                print(f"  Processed: {filename} -> {dest_path}")
        except Exception as e:
            print(f"  Error processing {filename}: {e}")

if __name__ == "__main__":
    src = r"source\Perspectives"
    dest = r"assets\images\projects\p1"
    compress_images(src, dest)
    print("Done.")
