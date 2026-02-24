#!/usr/bin/env python3
"""
Enhanced configuration validator with register metadata support and crop constraint validation
Supports randomization with constraint checking
"""

import json
import sys
import argparse
import random
from pathlib import Path
from typing import Dict, Any

class RegisterConfigValidator:
    def __init__(self, config_path: str):
        self.config_path = Path(config_path)
        self.config = None
        self.registers = {}
        self.metadata = {}
        
    def load_config(self):
        """Load configuration from JSON file"""
        with open(self.config_path, 'r') as f:
            self.config = json.load(f)
        
        if "registers" in self.config:
            self.registers = self.config["registers"]
        else:
            # Legacy format - convert to new format
            self.registers = self._convert_legacy_config()
        
        self.metadata = self.config.get("metadata", {})
        return True
    
    def _convert_legacy_config(self):
        """Convert legacy flat config to register format"""
        legacy_to_register = {
            "in_width": {"min": 1, "max": 16384, "bits": 14, "description": "Input image width"},
            "in_height": {"min": 1, "max": 16384, "bits": 14, "description": "Input image height"},
            "x": {"min": 0, "max": 16383, "bits": 14, "description": "Crop start X coordinate"},
            "y": {"min": 0, "max": 16383, "bits": 14, "description": "Crop start Y coordinate"},
            "w": {"min": 1, "max": 16384, "bits": 14, "description": "Crop width"},
            "h": {"min": 1, "max": 16384, "bits": 14, "description": "Crop height"}
        }
        
        registers = {}
        for key, value in self.config.items():
            if key in legacy_to_register:
                registers[key] = {
                    "value": value,
                    **legacy_to_register[key],
                    "random_enable": False
                }
        return registers
    
    def validate_registers(self):
        """Validate all register configurations"""
        for reg_name, reg_config in self.registers.items():
            self._validate_register(reg_name, reg_config)
        return True
    
    def _validate_register(self, name: str, config: Dict[str, Any]):
        """Validate individual register configuration"""
        required_keys = ["value", "min", "max", "bits"]
        for key in required_keys:
            if key not in config:
                raise ValueError(f"Register '{name}' missing required key: {key}")
        
        value = config["value"]
        min_val = config["min"]
        max_val = config["max"]
        bits = config["bits"]
        
        # Check value range
        if value < min_val or value > max_val:
            raise ValueError(f"Register '{name}' value {value} out of range [{min_val}, {max_val}]")
        
        # Check bit width
        max_bits_value = (1 << bits) - 1
        if max_val > max_bits_value:
            raise ValueError(f"Register '{name}' max value {max_val} exceeds {bits}-bit limit ({max_bits_value})")
        
        # Check min/max consistency
        if min_val >= max_val:
            raise ValueError(f"Register '{name}' min value {min_val} must be less than max value {max_val}")
        
        return True
    
    def randomize_registers(self, image_meta_path: str = None):
        """Randomize registers that have randomization enabled with constraint checking"""
        modified = False
        max_attempts = 100
        
        # Get current image dimensions if available
        img_width = None
        img_height = None
        if image_meta_path:
            with open(image_meta_path, 'r') as f:
                image_meta = json.load(f)
            img_width = image_meta["width"]
            img_height = image_meta["height"]
        
        for attempt in range(max_attempts):
            temp_registers = self.registers.copy()
            
            # Randomize enabled registers
            for reg_name, reg_config in temp_registers.items():
                if reg_config.get("random_enable", False):
                    old_value = reg_config["value"]
                    min_val = reg_config["min"]
                    max_val = reg_config["max"]
                    
                    # Generate random value within range
                    new_value = random.randint(min_val, max_val)
                    reg_config["value"] = new_value
                    
                    if old_value != new_value:
                        print(f"Randomized {reg_name}: {old_value} -> {new_value}")
                        modified = True
            
            # Check crop constraints if we have image metadata
            if img_width and img_height:
                try:
                    self._validate_crop_constraints(temp_registers, img_width, img_height)
                    # If we get here, constraints are satisfied
                    self.registers = temp_registers
                    break
                except ValueError as e:
                    if attempt < max_attempts - 1:
                        print(f"Constraint violation on attempt {attempt + 1}: {e}")
                        continue
                    else:
                        raise ValueError(f"Failed to find valid random configuration after {max_attempts} attempts")
            else:
                # No image metadata, just use the random values
                self.registers = temp_registers
                break
        
        return modified
    
    def _validate_crop_constraints(self, registers: Dict[str, Any], img_width: int, img_height: int):
        """Validate crop parameters against image dimensions"""
        in_width = registers["in_width"]["value"]
        in_height = registers["in_height"]["value"]
        x = registers["x"]["value"]
        y = registers["y"]["value"]
        w = registers["w"]["value"]
        h = registers["h"]["value"]
        
        # Validate dimensions match
        if in_width != img_width or in_height != img_height:
            raise ValueError(f"Input dimensions mismatch: config {in_width}x{in_height} vs image {img_width}x{img_height}")
        
        # Validate crop bounds
        if x + w > img_width:
            raise ValueError(f"Crop width exceeds input width: {x} + {w} > {img_width}")
        
        if y + h > img_height:
            raise ValueError(f"Crop height exceeds input height: {y} + {h} > {img_height}")
        
        return True
    
    def validate_crop_constraints(self, image_meta_path: str):
        """Validate crop parameters against image dimensions"""
        with open(image_meta_path, 'r') as f:
            image_meta = json.load(f)
        
        img_width = image_meta["width"]
        img_height = image_meta["height"]
        
        return self._validate_crop_constraints(self.registers, img_width, img_height)
    
    def get_flat_config(self):
        """Get flat configuration for backward compatibility"""
        flat_config = {}
        for reg_name, reg_config in self.registers.items():
            flat_config[reg_name] = reg_config["value"]
        return flat_config
    
    def save_config(self, output_path: str = None):
        """Save configuration back to JSON file"""
        if output_path is None:
            output_path = self.config_path
        
        output_data = {
            "registers": self.registers,
            "metadata": self.metadata
        }
        
        with open(output_path, 'w') as f:
            json.dump(output_data, f, indent=2)
        
        print(f"Configuration saved to: {output_path}")
        return True

def main():
    parser = argparse.ArgumentParser(description='Enhanced register configuration validator with constraint checking')
    parser.add_argument('--config', required=True, help='Configuration JSON file')
    parser.add_argument('--image-meta', help='Image metadata JSON file for crop validation')
    parser.add_argument('--randomize', action='store_true', help='Randomize registers with random_enable=true')
    parser.add_argument('--output', help='Output JSON file (default: overwrite input)')
    
    args = parser.parse_args()
    
    try:
        validator = RegisterConfigValidator(args.config)
        validator.load_config()
        
        print("Validating register configurations...")
        validator.validate_registers()
        print("✓ Register validation passed")
        
        if args.image_meta:
            print("Validating crop constraints...")
            validator.validate_crop_constraints(args.image_meta)
            print("✓ Crop constraints validation passed")
        
        if args.randomize:
            print("Randomizing enabled registers...")
            modified = validator.randomize_registers(args.image_meta)
            if modified:
                output_path = args.output or args.config
                validator.save_config(output_path)
                print(f"✓ Configuration randomized and saved to: {output_path}")
            else:
                print("No registers needed randomization")
        
        print("\n✓ All validations passed!")
        print("Register summary:")
        for reg_name, reg_config in validator.registers.items():
            print(f"  {reg_name}: {reg_config['value']} [{reg_config['min']}-{reg_config['max']}] ({reg_config['bits']} bits)")
        
        return 0
        
    except Exception as e:
        print(f"✗ Validation failed: {e}")
        return 1

if __name__ == '__main__':
    sys.exit(main())