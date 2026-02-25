import argparse
from pathlib import Path
import numpy as np
from python.reference.config import load_crop_config
from python.reference.image_io import load_image_from_meta, save_pgm_ascii
from python.reference.crop import crop_from_config
from python.reference.metrics import psnr, hist

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--meta', default='data/image_meta.json')
    parser.add_argument('--cfg', default='data/crop_config.json')
    parser.add_argument('--out', default='data/out/crop_output.pgm')
    args = parser.parse_args()
    img = load_image_from_meta(args.meta)
    cfg = load_crop_config(args.cfg)
    out = crop_from_config(img, cfg)
    out_path = Path(args.out)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    save_pgm_ascii(str(out_path), out)
    p = psnr(img[cfg["y"]:cfg["y"]+cfg["h"], cfg["x"]:cfg["x"]+cfg["w"]], out, 255)
    h, edges = hist(out)
    print(f'psnr={p:.4f} dB')
    print(f'hist_bins={len(h)} min={out.min()} max={out.max()}')

if __name__ == '__main__':
    main()
