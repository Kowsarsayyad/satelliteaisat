
import numpy as np
def compute_ndvi_rgb(img_bgr):
    img = img_bgr.astype('float32')
    if img.max() > 1.0: img = img/255.0
    nir = img[:,:,0]; red = img[:,:,2]
    ndvi = (nir-red)/(nir+red+1e-6)
    return ndvi
def colorize(arr):
    import cv2
    norm = (arr - arr.min())/(arr.max()-arr.min()+1e-9)
    vis = (norm*255).astype('uint8')
    return vis
