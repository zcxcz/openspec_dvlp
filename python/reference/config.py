import json
from typing import Dict

def load_crop_config(path: str) -> Dict[str, int]:
    with open(path, 'r') as f:
        cfg = json.load(f)
    keys = ["in_width", "in_height", "x", "y", "w", "h"]
    for k in keys:
        if k not in cfg:
            raise KeyError(f"Missing key: {k}")
    return {k: int(cfg[k]) for k in keys}
