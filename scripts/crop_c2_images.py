import os
from PIL import Image

def auto_crop():
    base_dir = r"assets\images\projects\c2"
    target_ref_path = os.path.join(base_dir, "work_03.webp")
    to_crop_files = ["work_02.webp", "work_11.webp"]

    if not os.path.exists(target_ref_path):
        print(f"Error: Reference file {target_ref_path} not found.")
        return

    # 1. 取得基準寬高比 (以 work_03.webp 作為標準)
    with Image.open(target_ref_path) as ref_img:
        ref_w, ref_h = ref_img.size
        target_ratio = ref_w / ref_h
        print(f"Reference Image (work_03.webp) size: {ref_w}x{ref_h}, Ratio: {target_ratio:.4f}")

    # 2. 裁切指定圖片 (上下對稱裁切)
    for filename in to_crop_files:
        path = os.path.join(base_dir, filename)
        if not os.path.exists(path):
            print(f"File {path} not found. Skipping.")
            continue
            
        try:
            with Image.open(path) as img:
                w, h = img.size
                current_ratio = w / h
                print(f"\nProcessing {filename}: {w}x{h}, Ratio: {current_ratio:.4f}")
                
                # 如果目前的圖片比例小於基準比例（表示圖片偏高，需要上下裁切）
                if current_ratio < target_ratio:
                    new_h = int(w / target_ratio)
                    y_offset = (h - new_h) // 2
                    box = (0, y_offset, w, y_offset + new_h)
                    
                    cropped_img = img.crop(box)
                    cropped_img.save(path, "WEBP", quality=80)
                    print(f"  -> Cropped vertically (centered) to {w}x{new_h}. Removed {y_offset}px from top and bottom.")
                # 如果目前的圖片比例大於基準比例（表示圖片偏寬，需要左右裁切）
                elif current_ratio > target_ratio:
                    new_w = int(h * target_ratio)
                    x_offset = (w - new_w) // 2
                    box = (x_offset, 0, x_offset + new_w, h)
                    
                    cropped_img = img.crop(box)
                    cropped_img.save(path, "WEBP", quality=80)
                    print(f"  -> Cropped horizontally (centered) to {new_w}x{h}. Removed {x_offset}px from left and right.")
                else:
                    print(f"  -> Ratio already matches. No crop needed.")
                    
        except Exception as e:
            print(f"Error processing {filename}: {e}")

if __name__ == "__main__":
    auto_crop()
