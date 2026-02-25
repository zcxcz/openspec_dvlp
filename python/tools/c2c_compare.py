#!/usr/bin/env python3
"""
C2C (Cycle-to-Cycle) comparison script for crop module
Compares Python reference output with HLS testbench output
"""

import sys
import argparse
from pathlib import Path

def read_pgm(path: str):
    """Read PGM file and return pixel data as list of lists"""
    with open(path, 'r') as f:
        # Read header
        magic = f.readline().strip()
        if magic != 'P2':
            raise ValueError("Only P2 ASCII PGM supported")
        
        # Skip comments
        line = f.readline().strip()
        while line.startswith('#'):
            line = f.readline().strip()
        
        # Read dimensions
        dims = line.split()
        if len(dims) != 2:
            dims += f.readline().strip().split()
        width, height = int(dims[0]), int(dims[1])
        
        # Read max value
        maxval = int(f.readline().strip())
        
        # Read pixel data
        pixels = []
        for line in f:
            pixels.extend([int(x) for x in line.strip().split()])
        
        # Reshape to 2D array
        img = []
        for r in range(height):
            row = pixels[r * width:(r + 1) * width]
            img.append(row)
        
        return img, width, height, maxval

def compare_images(img1, img2, tol=0):
    """Compare two images pixel by pixel"""
    if len(img1) != len(img2):
        return False, f"Height mismatch: {len(img1)} vs {len(img2)}"
    
    for r in range(len(img1)):
        if len(img1[r]) != len(img2[r]):
            return False, f"Width mismatch at row {r}: {len(img1[r])} vs {len(img2[r])}"
        
        for c in range(len(img1[r])):
            diff = abs(img1[r][c] - img2[r][c])
            if diff > tol:
                return False, f"Pixel mismatch at ({r},{c}): {img1[r][c]} vs {img2[r][c]} (diff={diff})"
    
    return True, "Images match"

def main():
    parser = argparse.ArgumentParser(description='C2C comparison for crop module')
    parser.add_argument('--ref', required=True, help='Reference image (Python output)')
    parser.add_argument('--dut', required=True, help='DUT image (HLS testbench output)')
    parser.add_argument('--tol', type=int, default=0, help='Pixel tolerance (default: 0)')
    
    args = parser.parse_args()
    
    try:
        ref_img, ref_w, ref_h, ref_max = read_pgm(args.ref)
        dut_img, dut_w, dut_h, dut_max = read_pgm(args.dut)
        
        print(f"Reference: {ref_w}x{ref_h}, max={ref_max}")
        print(f"DUT: {dut_w}x{dut_h}, max={dut_max}")
        
        match, msg = compare_images(ref_img, dut_img, args.tol)
        
        if match:
            print("✓ C2C PASSED: Images match within tolerance")
            return 0
        else:
            print(f"✗ C2C FAILED: {msg}")
            return 1
            
    except Exception as e:
        print(f"Error: {e}")
        return 1

if __name__ == '__main__':
    sys.exit(main())