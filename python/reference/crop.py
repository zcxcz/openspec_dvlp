import numpy as np

def crop(img: np.ndarray, x: int, y: int, w: int, h: int) -> np.ndarray:
    return img[y:y+h, x:x+w]

def crop_from_config(img: np.ndarray, cfg: dict) -> np.ndarray:
    return crop(img, int(cfg["x"]), int(cfg["y"]), int(cfg["w"]), int(cfg["h"]))
