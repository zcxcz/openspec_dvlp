#!/usr/bin/env python3
"""
Enhanced crop module with register metadata support
"""

import json
import numpy as np
from pathlib import Path
from typing import Dict, Any, Tuple

def load_crop_config_enhanced(config_path: str) -> Dict[str, Any]:
    """Load enhanced crop configuration with register metadata"""
    with open(config_path, 'r') as f:
        config = json.load(f)
    
    if "registers" in config:
        # New format with register metadata
        registers = config["registers"]
        flat_config = {}
        for reg_name, reg_data in registers.items():
            flat_config[reg_name] = reg_data["value"]
        return flat_config
    else:
        # Legacy flat format
        return config

def crop_from_config_enhanced(img: np.ndarray, config_path: str) -> np.ndarray:
    """Crop image using enhanced configuration"""
    config = load_crop_config_enhanced(config_path)
    
    # Extract parameters
    x = config.get("x", config.get("crop_x", 0))
    y = config.get("y", config.get("crop_y", 0))
    w = config.get("w", config.get("crop_w", img.shape[1]))
    h = config.get("h", config.get("crop_h", img.shape[0]))
    
    return crop_image(img, x, y, w, h)

def crop_image(img: np.ndarray, x: int, y: int, w: int, h: int) -> np.ndarray:
    """Core crop function"""
    H, W = img.shape
    
    # Validate crop parameters
    if x < 0 or y < 0:
        raise ValueError("Crop coordinates must be non-negative")
    if w <= 0 or h <= 0:
        raise ValueError("Crop dimensions must be positive")
    if x + w > W:
        raise ValueError(f"Crop width {w} at x={x} exceeds image width {W}")
    if y + h > H:
        raise ValueError(f"Crop height {h} at y={y} exceeds image height {H}")
    
    return img[y:y+h, x:x+w]

def validate_crop_config_enhanced(config_path: str, image_meta_path: str = None) -> bool:
    """Validate enhanced crop configuration"""
    with open(config_path, 'r') as f:
        config = json.load(f)
    
    if "registers" not in config:
        # Legacy format - basic validation
        required_keys = ["in_width", "in_height", "x", "y", "w", "h"]
        for key in required_keys:
            if key not in config:
                raise ValueError(f"Missing required key: {key}")
        return True
    
    # Enhanced format validation
    registers = config["registers"]
    
    for reg_name, reg_data in registers.items():
        # Validate register structure
        required_keys = ["value", "min", "max", "bits"]
        for key in required_keys:
            if key not in reg_data:
                raise ValueError(f"Register '{reg_name}' missing required key: {key}")
        
        value = reg_data["value"]
        min_val = reg_data["min"]
        max_val = reg_data["max"]
        
        # Validate value range
        if value < min_val or value > max_val:
            raise ValueError(f"Register '{reg_name}' value {value} out of range [{min_val}, {max_val}]")
        
        # Validate min/max consistency
        if min_val >= max_val:
            raise ValueError(f"Register '{reg_name}' min value {min_val} must be less than max value {max_val}")
    
    # Validate against image metadata if provided
    if image_meta_path:
        with open(image_meta_path, 'r') as f:
            image_meta = json.load(f)
        
        img_width = image_meta["width"]
        img_height = image_meta["height"]
        
        in_width = registers["in_width"]["value"]
        in_height = registers["in_height"]["value"]
        x = registers["x"]["value"]
        y = registers["y"]["value"]
        w = registers["w"]["value"]
        h = registers["h"]["value"]
        
        # Check dimensions match
        if in_width != img_width or in_height != img_height:
            raise ValueError(f"Dimension mismatch: config {in_width}x{in_height} vs image {img_width}x{img_height}")
        
        # Check crop bounds
        if x + w > img_width:
            raise ValueError(f"Crop width exceeds image width: {x} + {w} > {img_width}")
        
        if y + h > img_height:
            raise ValueError(f"Crop height exceeds image height: {y} + {h} > {img_height}")
    
    return True