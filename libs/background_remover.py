import numpy as np
import mediapipe as mp
import os
from mediapipe.tasks import python
from mediapipe.tasks.python import vision

BG_COLOR = (192, 192, 192) # gray
MASK_COLOR = (255, 255, 255) # white

current_dir = os.getcwd()
model_path = os.path.join(current_dir, "models", "selfie_segmenter.tflite")

if not os.path.exists(model_path):
    raise FileNotFoundError(f"Không tìm thấy model tại: {model_path}")

base_options = python.BaseOptions(model_asset_path=model_path)
options = vision.ImageSegmenterOptions(base_options=base_options, output_category_mask=True)
segmenter = vision.ImageSegmenter.create_from_options(options)

def remove_background(frame: np.ndarray) -> np.ndarray:
    mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=frame)
    segmentation_result = segmenter.segment(mp_image)
    category_mask = segmentation_result.category_mask

    image_data = mp_image.numpy_view()
    
    bg_image = np.zeros(image_data.shape, dtype=np.uint8)
    bg_image[:] = BG_COLOR
    
    mask = category_mask.numpy_view()
    if mask.ndim == 3:
        mask = np.squeeze(mask)
    
    condition = np.stack((mask,) * 3, axis=-1) > 0.1
    
    output_frame = np.where(condition, bg_image, image_data) 

    return output_frame