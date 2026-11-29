import os
# pyrefly: ignore [missing-import]
from PIL import Image, ImageOps

def process_ev1_assets():
    source_dir = r"source\2026_PXP"
    img_dest_dir = r"assets\images\projects\ev1"

    os.makedirs(img_dest_dir, exist_ok=True)

    # banner/thumb + curated gallery selection (10 photos total out of 19)
    banner_file = "WU5_6408 2.jpg"
    gallery_files = [
        "0M2A1335.jpg",
        "WU5_6416 2.jpg",
        "0M2A1357.jpg",
        "WU5_6422 2.jpg",
        "0M2A1339.jpg",
        "WU5_6431 2.jpg",
        "0M2A1354.jpg",
        "0M2A1469.jpg",
        "0M2A1360.jpg",
    ]

    max_size = 1920

    def save_webp(filename, dest_path):
        src_path = os.path.join(source_dir, filename)
        with Image.open(src_path) as img:
            img = ImageOps.exif_transpose(img)
            if img.mode in ("P", "CMYK"):
                img = img.convert("RGBA" if img.mode == "P" else "RGB")
            elif img.mode == "RGBA":
                img = img.convert("RGB")

            width, height = img.size
            if max(width, height) > max_size:
                if width > height:
                    new_width = max_size
                    new_height = int(max_size * height / width)
                else:
                    new_height = max_size
                    new_width = int(max_size * width / height)
                img = img.resize((new_width, new_height), Image.Resampling.LANCZOS)

            img.save(dest_path, "WEBP", quality=80)
            return img.size

    print("=== Processing Images for ev1 ===")

    banner_dest = os.path.join(img_dest_dir, "banner.webp")
    size = save_webp(banner_file, banner_dest)
    print(f"  Saved banner.webp ({size[0]}x{size[1]}) from {banner_file}")

    thumb_dest = os.path.join(img_dest_dir, "thumb.webp")
    save_webp(banner_file, thumb_dest)
    print(f"  Saved thumb.webp from {banner_file}")

    for i, filename in enumerate(gallery_files, 1):
        dest_filename = f"work_{i:02d}.webp"
        dest_path = os.path.join(img_dest_dir, dest_filename)
        size = save_webp(filename, dest_path)
        print(f"  [{i}/{len(gallery_files)}] Saved {dest_filename} ({size[0]}x{size[1]}) from {filename}")

if __name__ == "__main__":
    process_ev1_assets()
    print("\nDone.")
