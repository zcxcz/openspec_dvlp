#!/usr/bin/env python3
"""
Enhanced end-to-end crop script with register metadata support
"""

import argparse
import json
import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

from python.reference.image_io import load_image_from_meta, save_pgm_ascii
from python.reference.crop_enhanced import crop_from_config_enhanced, validate_crop_config_enhanced
from python.reference.metrics import psnr

def main():
    parser = argparse.ArgumentParser(description='Run crop module end-to-end with enhanced config')
    parser.add_argument('--meta', required=True, help='Path to image meta JSON')
    parser.add_argument('--cfg', required=True, help='Path to crop config JSON (enhanced format)')
    parser.add_argument('--out', required=True, help='Output PGM file path')
    parser.add_argument('--validate-only', action='store_true', help='Only validate configuration without processing')
    
    args = parser.parse_args()
    
    try:
        # Validate configuration first
        print("Validating configuration...")
        validate_crop_config_enhanced(args.cfg, args.meta)
        print("✓ Configuration validation passed")
        
        if args.validate_only:
            print("✓ Configuration is valid")
            return 0
        
        # Load data and config
        print("Loading image...")
        img = load_image_from_meta(args.meta)
        print(f"Loaded image: {img.shape}")
        
        # Apply crop
        print("Applying crop...")
        cropped_img = crop_from_config_enhanced(img, args.cfg)
        print(f"Cropped image: {cropped_img.shape}")
        
        # Save output and calculate metrics
        print("Saving output...")
        with open(args.meta) as f:
            meta = json.load(f)
        save_pgm_ascii(args.out, cropped_img)
        
        # Calculate metrics
        if img.shape == cropped_img.shape:
            psnr_val = psnr(img, cropped_img)
            print(f"PSNR: {psnr_val:.2f} dB")
        else:
            print("PSNR: N/A (different dimensions)")
        
        print(f"✓ Processing complete. Output saved to: {args.out}")
        return 0
        
    except Exception as e:
        print(f"✗ Error: {e}")
        return 1

if __name__ == '__main__':
    sys.exit(main())