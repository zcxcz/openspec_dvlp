#!/usr/bin/env python3
"""
Enhanced end-to-end test script with register metadata and randomization support
"""

import os
import sys
import subprocess
from pathlib import Path

def run_command(cmd, cwd=None):
    """Run command and return success status"""
    print(f"Running: {cmd}")
    result = subprocess.run(cmd, shell=True, cwd=cwd)
    return result.returncode == 0

def main():
    project_root = Path(__file__).parent.parent.parent
    
    print("=== Enhanced Crop Module Test Suite ===")
    print("Testing register metadata, validation, and randomization features")
    
    # Step 1: Validate enhanced configuration
    print("\n1. Validating enhanced configuration...")
    if not run_command(f"PYTHONPATH={project_root} python3 python/tools/validate_registers_enhanced.py --config data/crop_config_test.json --image-meta data/image_meta.json"):
        return 1
    
    # Step 2: Randomize configuration
    print("\n2. Randomizing configuration...")
    if not run_command(f"PYTHONPATH={project_root} python3 python/tools/validate_registers_enhanced.py --config data/crop_config_test.json --image-meta data/image_meta.json --randomize --output data/crop_config_test_random.json"):
        return 1
    
    # Step 3: Run Python model with enhanced config
    print("\n3. Running Python model with enhanced configuration...")
    if not run_command(f"PYTHONPATH={project_root} python3 python/tools/run_crop_enhanced.py --meta data/image_meta.json --cfg data/crop_config_test_random.json --out data/out/crop_output_enhanced.pgm"):
        return 1
    
    # Step 4: Run HLS model with enhanced config
    print("\n4. Running HLS model with enhanced configuration...")
    if not run_command(f"cd data && ../tb_crop_enhanced image_meta.json crop_config_test_random.json ../data/out/crop_output_enhanced_hls.pgm"):
        return 1
    
    # Step 5: Compare results
    print("\n5. Comparing Python and HLS outputs...")
    if not run_command(f"PYTHONPATH={project_root} python3 python/tools/c2c_compare.py --ref data/out/crop_output_enhanced.pgm --dut data/out/crop_output_enhanced_hls.pgm"):
        return 1
    
    # Step 6: Show register metadata summary
    print("\n6. Register metadata summary:")
    try:
        import json
        with open('data/crop_config_test_random.json') as f:
            config = json.load(f)
        for k, v in config['registers'].items():
            print(f"  {k}: {v['value']} [{v['min']}-{v['max']}] ({v['bits']} bits)")
    except Exception as e:
        print(f"Error showing register summary: {e}")
    
    print("\n=== Enhanced Test Suite Complete ===")
    print("✓ All tests passed!")
    print("✓ Register metadata validation working")
    print("✓ Randomization working")
    print("✓ Python/HLS consistency verified")
    print("✓ Enhanced JSON format supported")
    
    return 0

if __name__ == '__main__':
    sys.exit(main())