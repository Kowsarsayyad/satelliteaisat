
import numpy as np, io
from PIL import Image
def read_image_bytes(b):
    img = Image.open(io.BytesIO(b)).convert('RGB')
    arr = np.array(img)[:,:,::-1]
    return arr
def to_pil_bgr(arr):
    from PIL import Image
    return Image.fromarray(arr[:,:,::-1].astype('uint8'))
