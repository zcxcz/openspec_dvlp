#!/usr/bin/env python3
"""
Comprehensive validation script for crop module
Verifies configuration consistency between Python and HLS models
"""

import json
import sys
import argparse
from pathlib import Path

def validate_crop_config(config_path):
    """Validate crop configuration"""
    with open(config_path, 'r') as f:
        cfg = json.load(f)
    
    required_keys = ["in_width", "in_height", "x", "y", "w", "h"]
    for key in required_keys:
        if key not in cfg:
            raise ValueError(f"Missing required key: {key}")
    
    # Validate ranges
    if cfg["x"] < 0 or cfg["y"] < 0:
        raise ValueError("Crop coordinates must be non-negative")
    
    if cfg["w"] <= 0 or cfg["h"] <= 0:
        raise ValueError("Crop dimensions must be positive")
    
    if cfg["x"] + cfg["w"] > cfg["in_width"]:
        raise ValueError(f"Crop width exceeds input width: {cfg['x']} + {cfg['w']} > {cfg['in_width']}")
    
    if cfg["y"] + cfg["h"] > cfg["in_height"]:
        raise ValueError(f"Crop height exceeds input height: {cfg['y']} + {cfg['h']} > {cfg['in_height']}")
    
    return True

def validate_image_meta(meta_path):
    """Validate image metadata"""
    with open(meta_path, 'r') as f:
        meta = json.load(f)
    
    required_keys = ["image_path", "width", "height", "channels", "format"]
    for key in required_keys:
        if key not in meta:
            raise ValueError(f"Missing required key: {key}")
    
    if meta["format"] != "pgm":
        raise ValueError("Only PGM format is supported")
    
    if meta["channels"] != 1:
        raise ValueError("Only single channel images are supported")
    
    # Check if image file exists
    img_path = Path(meta_path).parent / meta["image_path"]
    if not img_path.exists():
        raise ValueError(f"Image file not found: {img_path}")
    
    return True

def validate_consistency(image_meta_path, crop_config_path):
    """Validate consistency between image meta and crop config"""
    with open(image_meta_path, 'r') as f:
        meta = json.load(f)
    
    with open(crop_config_path, 'r') as f:
        cfg = json.load(f)
    
    # Check if crop dimensions fit within image dimensions
    if cfg["in_width"] != meta["width"] or cfg["in_height"] != meta["height"]:
        raise ValueError(f"Dimension mismatch: config {cfg['in_width']}x{cfg['in_height']} vs meta {meta['width']}x{meta['height']}")
    
    return True

def main():
    parser = argparse.ArgumentParser(description='Validate crop module configuration')
    parser.add_argument('--meta', required=True, help='Image metadata JSON file')
    parser.add_argument('--cfg', required=True, help='Crop configuration JSON file')
    
    args = parser.parse_args()
    
    try:
        print("Validating image metadata...")
        validate_image_meta(args.meta)
        print("✓ Image metadata validation passed")
        
        print("Validating crop configuration...")
        validate_crop_config(args.cfg)
        print("✓ Crop configuration validation passed")
        
        print("Validating consistency...")
        validate_consistency(args.meta, args.cfg)
        print("✓ Configuration consistency validation passed")
        
        print("\n✓ All validations passed! Configuration is ready for both Python and HLS models.")
        return 0
        
    except Exception as e:
        print(f"✗ Validation failed: {e}")
        return 1

if __name__ == '__main__':
    sys.exit(main())