import os
# pyrefly: ignore [missing-import]
from PIL import Image, ImageOps

def process_p5_assets():
    source_dir = r"source\2026_Linz"
    img_dest_dir = r"assets\images\projects\p5"

    os.makedirs(img_dest_dir, exist_ok=True)

    # (source filename, rotate 90° clockwise?)
    files = [
        ("SoundCampus_Day2_Performance7_Sabiswabis_2026 1.jpg", False),
        ("SoundCampus_Day2_Performance7_Sabiswabis_2026 2.jpg", False),
        ("SoundCampus_Day2_Performance7_Sabiswabis_2026 3.jpg", False),
        ("SoundCampus_Day2_Performance7_Sabiswabis_2026 4.jpg", True),
        ("SoundCampus_Day2_Performance7_Sabiswabis_2026 5.jpg", True),
        ("SoundCampus_Day2_Performance7_Sabiswabis_2026 6.jpg", False),
    ]

    print("=== Processing Images for p5 ===")
    max_size = 1920

    for i, (filename, rotate_cw) in enumerate(files, 1):
        src_path = os.path.join(source_dir, filename)
        dest_filename = f"work_{i:02d}.webp"
        dest_path = os.path.join(img_dest_dir, dest_filename)

        try:
            with Image.open(src_path) as img:
                img = ImageOps.exif_transpose(img)

                if img.mode in ("P", "CMYK"):
                    img = img.convert("RGBA" if img.mode == "P" else "RGB")
                elif img.mode == "RGBA":
                    img = img.convert("RGB")

                if rotate_cw:
                    img = img.transpose(Image.Transpose.ROTATE_270)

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
                print(f"  [{i}/{len(files)}] Saved image: {dest_filename} ({img.size[0]}x{img.size[1]})")

                if i == 4:
                    thumb_path = os.path.join(img_dest_dir, "thumb.webp")
                    img.save(thumb_path, "WEBP", quality=80)
                    print(f"  -> Created thumb.webp from {filename}")

        except Exception as e:
            print(f"  Error processing image {filename}: {e}")

if __name__ == "__main__":
    process_p5_assets()
    print("\nDone.")
