import json
from pathlib import Path
from typing import Tuple
import numpy as np

def load_image_meta(meta_path: str):
    p = Path(meta_path)
    with p.open('r') as f:
        meta = json.load(f)
    required = ["image_path", "width", "height", "channels", "format"]
    for k in required:
        if k not in meta:
            raise KeyError(f"Missing key in image meta: {k}")
    # resolve image path relative to meta file
    img_path = Path(meta.get("image_path"))
    if not img_path.is_absolute():
        img_path = (p.parent / img_path).resolve()
    meta["image_path"] = str(img_path)
    return meta

def load_pgm_ascii(path: str, width: int, height: int) -> np.ndarray:
    with open(path, 'r') as f:
        magic = f.readline().strip()
        if magic != 'P2':
            raise ValueError("Only P2 ASCII PGM supported")
        # skip comments
        line = f.readline().strip()
        while line.startswith('#'):
            line = f.readline().strip()
        # width height
        wh = line.split()
        if len(wh) != 2:
            # maybe next line has height
            wh += f.readline().strip().split()
        w, h = map(int, wh[:2])
        maxval = int(f.readline().strip())
        vals = []
        for token in f.read().split():
            vals.append(int(token))
        arr = np.array(vals, dtype=np.uint16 if maxval > 255 else np.uint8)
        arr = arr.reshape(h, w)
        if w != width or h != height:
            raise ValueError(f"Meta size {width}x{height} != file size {w}x{h}")
        return arr

def load_image_from_meta(meta_path: str) -> np.ndarray:
    meta = load_image_meta(meta_path)
    fmt = meta["format"].lower()
    w, h, c = int(meta["width"]), int(meta["height"]), int(meta["channels"])
    img_path = meta["image_path"]
    if fmt == "pgm":
        if c != 1:
            raise ValueError("PGM loader expects channels==1")
        img = load_pgm_ascii(img_path, w, h)
        return img
    else:
        raise ValueError(f"Unsupported image format: {fmt}")

def save_pgm_ascii(path: str, img: np.ndarray):
    h, w = img.shape
    maxval = int(img.max()) if img.size > 0 else 255
    if maxval <= 255:
        dtype = np.uint8
        maxval = 255
    else:
        dtype = np.uint16
    arr = img.astype(dtype)
    with open(path, 'w') as f:
        f.write('P2\n')
        f.write(f'{w} {h}\n')
        f.write(f'{maxval}\n')
        for r in range(h):
            row = ' '.join(str(int(v)) for v in arr[r])
            f.write(row + '\n')
