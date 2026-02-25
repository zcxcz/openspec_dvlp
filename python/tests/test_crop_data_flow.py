from pathlib import Path
import numpy as np
from python.reference.config import load_crop_config
from python.reference.image_io import load_image_from_meta
from python.reference.crop import crop_from_config

def repo_root() -> Path:
    return Path(__file__).resolve().parents[2]

def test_crop_data_flow_with_meta_and_config():
    root = repo_root()
    meta_path = root / "data" / "image_meta.json"
    cfg_path = root / "data" / "crop_config.json"
    img = load_image_from_meta(str(meta_path))
    cfg = load_crop_config(str(cfg_path))
    out = crop_from_config(img, cfg)
    y, x, h, w = cfg["y"], cfg["x"], cfg["h"], cfg["w"]
    assert out.shape == (h, w)
    assert np.array_equal(out, img[y:y+h, x:x+w])
