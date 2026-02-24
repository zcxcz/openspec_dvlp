#!/usr/bin/env python3
"""
Comprehensive test suite for crop module C2C verification
Runs Python model, HLS testbench, and compares results
"""

import subprocess
import sys
import json
from pathlib import Path

def run_command(cmd, cwd=None):
    """Run a command and return success status"""
    try:
        result = subprocess.run(cmd, shell=True, cwd=cwd, capture_output=True, text=True)
        if result.returncode != 0:
            print(f"Command failed: {cmd}")
            print(f"Error: {result.stderr}")
            return False
        return True
    except Exception as e:
        print(f"Exception running command: {cmd}")
        print(f"Error: {e}")
        return False

def main():
    project_root = Path(__file__).parent.parent.parent
    
    print("=== Crop Module C2C Verification ===")
    print(f"Project root: {project_root}")
    
    # Step 1: Validate configuration
    print("\n1. Validating configuration...")
    if not run_command(f"PYTHONPATH={project_root} python3 python/tools/validate_config.py --meta data/image_meta.json --cfg data/crop_config.json", cwd=project_root):
        print("✗ Configuration validation failed")
        return 1
    
    # Step 2: Run Python model
    print("\n2. Running Python reference model...")
    if not run_command(f"PYTHONPATH={project_root} python3 python/tools/run_crop.py --meta data/image_meta.json --cfg data/crop_config.json --out data/out/crop_output_python.pgm", cwd=project_root):
        print("✗ Python model execution failed")
        return 1
    
    # Step 3: Run HLS testbench
    print("\n3. Running HLS testbench...")
    if not run_command("./src/hls/tb_crop_standalone", cwd=project_root):
        print("✗ HLS testbench execution failed")
        return 1
    
    # Step 4: Compare results
    print("\n4. Comparing results...")
    if not run_command(f"PYTHONPATH={project_root} python3 python/tools/c2c_compare.py --ref data/out/crop_output_python.pgm --dut data/out/crop_output_standalone.pgm", cwd=project_root):
        print("✗ C2C comparison failed")
        return 1
    
    print("\n=== C2C Verification Complete ===")
    print("✓ All tests passed!")
    print("✓ Python reference model: data/out/crop_output_python.pgm")
    print("✓ HLS testbench output: data/out/crop_output_standalone.pgm")
    print("✓ Results match perfectly - C2C verification successful!")
    
    return 0

if __name__ == '__main__':
    sys.exit(main())