"""
Generic image converter for new/updated project pages.

Takes raw photos from a source/ folder, compresses them to WEBP (quality 80,
max 1920px on the long edge, EXIF-orientation corrected) and writes them into
assets/images/projects/{id}/ using this site's naming convention
(banner.webp, thumb.webp, work_01.webp, work_02.webp, ...).

Replaces writing a one-off convert_<id>.py script per project.

Examples
--------
Regenerate only banner + thumb (gallery untouched):
    python scripts/convert_project.py --id ev1 --source "source/2026_PXP" \
        --banner "WU5_6410 2.jpg" --thumb "0M2A1341.jpg"

Full project: banner, thumb (defaults to banner if omitted), and an ordered
gallery, with specific files rotated 90 degrees clockwise:
    python scripts/convert_project.py --id p5 --source "source/2026_Linz" \
        --banner work1.jpg --thumb work4.jpg \
        --gallery work1.jpg work2.jpg work3.jpg work4.jpg work5.jpg work6.jpg \
        --rotate work4.jpg work5.jpg

With no --gallery, every image file in --source is used (sorted by name).
"""
import argparse
import glob
import os
# pyrefly: ignore [missing-import]
from PIL import Image, ImageOps

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MAX_SIZE = 1920
QUALITY = 80
EXTENSIONS = ("*.jpg", "*.JPG", "*.jpeg", "*.JPEG", "*.png", "*.PNG")


def save_webp(src_path, dest_path, rotate_cw=False):
    with Image.open(src_path) as img:
        img = ImageOps.exif_transpose(img)

        if img.mode in ("P", "CMYK"):
            img = img.convert("RGBA" if img.mode == "P" else "RGB")
        elif img.mode == "RGBA":
            img = img.convert("RGB")

        if rotate_cw:
            img = img.transpose(Image.Transpose.ROTATE_270)

        width, height = img.size
        if max(width, height) > MAX_SIZE:
            if width > height:
                new_width = MAX_SIZE
                new_height = int(MAX_SIZE * height / width)
            else:
                new_height = MAX_SIZE
                new_width = int(MAX_SIZE * width / height)
            img = img.resize((new_width, new_height), Image.Resampling.LANCZOS)

        img.save(dest_path, "WEBP", quality=QUALITY)
        return img.size


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--id", required=True, help="Project id, e.g. p5 / ev1 — output goes to assets/images/projects/{id}/")
    parser.add_argument("--source", required=True, help="Source folder, relative to repo root or absolute, e.g. source/2026_PXP")
    parser.add_argument("--banner", help="Source filename to use as banner.webp")
    parser.add_argument("--thumb", help="Source filename to use as thumb.webp (defaults to --banner)")
    parser.add_argument("--gallery", nargs="*", help="Ordered list of source filenames -> work_01.webp, work_02.webp, ... If omitted, every image in --source is used (sorted).")
    parser.add_argument("--rotate", nargs="*", default=[], help="Filenames (matching --banner/--thumb/--gallery entries) to rotate 90 degrees clockwise")
    args = parser.parse_args()

    source_dir = args.source if os.path.isabs(args.source) else os.path.join(ROOT, args.source)
    dest_dir = os.path.join(ROOT, "assets", "images", "projects", args.id)
    os.makedirs(dest_dir, exist_ok=True)
    rotate_set = set(args.rotate)

    if args.banner:
        dest_path = os.path.join(dest_dir, "banner.webp")
        size = save_webp(os.path.join(source_dir, args.banner), dest_path, args.banner in rotate_set)
        print(f"  Saved banner.webp ({size[0]}x{size[1]}) from {args.banner}")

    thumb_src = args.thumb or args.banner
    if thumb_src:
        dest_path = os.path.join(dest_dir, "thumb.webp")
        size = save_webp(os.path.join(source_dir, thumb_src), dest_path, thumb_src in rotate_set)
        print(f"  Saved thumb.webp ({size[0]}x{size[1]}) from {thumb_src}")

    gallery = args.gallery
    if gallery is None and not args.banner and not args.thumb:
        files = []
        for ext in EXTENSIONS:
            files.extend(glob.glob(os.path.join(source_dir, ext)))
        gallery = sorted(os.path.basename(f) for f in set(os.path.realpath(f) for f in files))

    if gallery:
        print(f"=== Gallery: {len(gallery)} images ===")
        for i, filename in enumerate(gallery, 1):
            dest_filename = f"work_{i:02d}.webp"
            dest_path = os.path.join(dest_dir, dest_filename)
            size = save_webp(os.path.join(source_dir, filename), dest_path, filename in rotate_set)
            print(f"  [{i}/{len(gallery)}] Saved {dest_filename} ({size[0]}x{size[1]}) from {filename}")

    print("\nDone.")


if __name__ == "__main__":
    main()
