import os
from PIL import Image

def crop_thumb():
    thumb_path = r"assets\images\projects\c2\thumb.webp"
    if not os.path.exists(thumb_path):
        print(f"Error: {thumb_path} does not exist. Please run convert_c2.py first.")
        return

    try:
        with Image.open(thumb_path) as img:
            width, height = img.size
            print(f"Original size: {width}x{height}")
            
            # 保留上方 70% 的高度，裁切掉下方 30% 較空或次要的區域
            crop_height = int(height * 0.70)
            box = (0, 0, width, crop_height)
            cropped_img = img.crop(box)
            
            # 儲存回原檔案
            cropped_img.save(thumb_path, "WEBP", quality=80)
            print(f"Successfully cropped thumb.webp to {width}x{crop_height} (top 70%)")
            
    except Exception as e:
        print(f"Error cropping image: {e}")

if __name__ == "__main__":
    crop_thumb()
