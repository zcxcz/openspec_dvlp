# 3x3滤波器工具模块
# 3x3 Filter Utilities for HLS ISP Demo

import json
from pathlib import Path
from typing import Dict, List, Optional

def parse_filter3x3_config(json_path: str) -> Dict:
    """解析3x3滤波器配置JSON文件"""
    try:
        with open(json_path, 'r') as f:
            config = json.load(f)
        
        if 'registers' not in config:
            raise ValueError("JSON文件格式错误：缺少'registers'字段")
        
        registers = config['registers']
        
        # 验证必需字段
        required_fields = [
            'in_width', 'in_height',
            'filter_coeff_00', 'filter_coeff_01', 'filter_coeff_02',
            'filter_coeff_10', 'filter_coeff_11', 'filter_coeff_12',
            'filter_coeff_20', 'filter_coeff_21', 'filter_coeff_22',
            'filter_div_shift', 'filter_rounding',
            'clip_enable', 'clip_min', 'clip_max'
        ]
        
        missing_fields = []
        for field in required_fields:
            if field not in registers:
                missing_fields.append(field)
        
        if missing_fields:
            raise ValueError(f"缺少必需字段: {missing_fields}")
        
        return config
        
    except FileNotFoundError:
        raise FileNotFoundError(f"配置文件未找到: {json_path}")
    except json.JSONDecodeError as e:
        raise ValueError(f"JSON解析错误: {e}")

def validate_filter3x3_registers(registers: Dict) -> List[str]:
    """验证3x3滤波器寄存器配置"""
    errors = []
    
    # 验证图像尺寸
    in_width = registers['in_width']['value']
    in_height = registers['in_height']['value']
    
    if in_width < 1 or in_width > 4096:
        errors.append(f"in_width值{in_width}超出范围[1, 4096]")
    
    if in_height < 1 or in_height > 4096:
        errors.append(f"in_height值{in_height}超出范围[1, 4096]")
    
    # 验证滤波器系数
    coeff_fields = [
        'filter_coeff_00', 'filter_coeff_01', 'filter_coeff_02',
        'filter_coeff_10', 'filter_coeff_11', 'filter_coeff_12',
        'filter_coeff_20', 'filter_coeff_21', 'filter_coeff_22'
    ]
    
    for field in coeff_fields:
        coeff = registers[field]['value']
        if coeff < -128 or coeff > 127:
            errors.append(f"{field}值{coeff}超出范围[-128, 127]")
    
    # 验证处理参数
    div_shift = registers['filter_div_shift']['value']
    if div_shift < 0 or div_shift > 15:
        errors.append(f"filter_div_shift值{div_shift}超出范围[0, 15]")
    
    rounding = registers['filter_rounding']['value']
    if rounding < 0 or rounding > 255:
        errors.append(f"filter_rounding值{rounding}超出范围[0, 255]")
    
    clip_enable = registers['clip_enable']['value']
    if clip_enable not in [0, 1]:
        errors.append(f"clip_enable值{clip_enable}必须是0或1")
    
    clip_min = registers['clip_min']['value']
    clip_max = registers['clip_max']['value']
    
    if clip_min < 0 or clip_min > 255:
        errors.append(f"clip_min值{clip_min}超出范围[0, 255]")
    
    if clip_max < 0 or clip_max > 255:
        errors.append(f"clip_max值{clip_max}超出范围[0, 255]")
    
    if clip_min > clip_max:
        errors.append(f"clip_min({clip_min})不能大于clip_max({clip_max})")
    
    return errors

def get_preset_filters() -> Dict[str, Dict]:
    """获取预设滤波器配置"""
    presets = {
        "identity": {
            "description": "恒等滤波器",
            "coeffs": {
                "filter_coeff_00": 0, "filter_coeff_01": 0, "filter_coeff_02": 0,
                "filter_coeff_10": 0, "filter_coeff_11": 1, "filter_coeff_12": 0,
                "filter_coeff_20": 0, "filter_coeff_21": 0, "filter_coeff_22": 0
            },
            "params": {
                "filter_div_shift": 0, "filter_rounding": 0,
                "clip_enable": 1, "clip_min": 0, "clip_max": 255
            }
        },
        "smooth": {
            "description": "平滑滤波器",
            "coeffs": {
                "filter_coeff_00": 1, "filter_coeff_01": 1, "filter_coeff_02": 1,
                "filter_coeff_10": 1, "filter_coeff_11": 1, "filter_coeff_12": 1,
                "filter_coeff_20": 1, "filter_coeff_21": 1, "filter_coeff_22": 1
            },
            "params": {
                "filter_div_shift": 3, "filter_rounding": 4,
                "clip_enable": 1, "clip_min": 0, "clip_max": 255
            }
        },
        "gaussian": {
            "description": "高斯平滑滤波器",
            "coeffs": {
                "filter_coeff_00": 1, "filter_coeff_01": 2, "filter_coeff_02": 1,
                "filter_coeff_10": 2, "filter_coeff_11": 4, "filter_coeff_12": 2,
                "filter_coeff_20": 1, "filter_coeff_21": 2, "filter_coeff_22": 1
            },
            "params": {
                "filter_div_shift": 4, "filter_rounding": 8,
                "clip_enable": 1, "clip_min": 0, "clip_max": 255
            }
        },
        "sharpen": {
            "description": "锐化滤波器",
            "coeffs": {
                "filter_coeff_00": 0, "filter_coeff_01": -1, "filter_coeff_02": 0,
                "filter_coeff_10": -1, "filter_coeff_11": 5, "filter_coeff_12": -1,
                "filter_coeff_20": 0, "filter_coeff_21": -1, "filter_coeff_22": 0
            },
            "params": {
                "filter_div_shift": 0, "filter_rounding": 0,
                "clip_enable": 1, "clip_min": 0, "clip_max": 255
            }
        },
        "sobel_x": {
            "description": "Sobel X方向边缘检测",
            "coeffs": {
                "filter_coeff_00": -1, "filter_coeff_01": 0, "filter_coeff_02": 1,
                "filter_coeff_10": -2, "filter_coeff_11": 0, "filter_coeff_12": 2,
                "filter_coeff_20": -1, "filter_coeff_21": 0, "filter_coeff_22": 1
            },
            "params": {
                "filter_div_shift": 0, "filter_rounding": 0,
                "clip_enable": 0, "clip_min": 0, "clip_max": 255
            }
        },
        "sobel_y": {
            "description": "Sobel Y方向边缘检测",
            "coeffs": {
                "filter_coeff_00": -1, "filter_coeff_01": -2, "filter_coeff_02": -1,
                "filter_coeff_10": 0, "filter_coeff_11": 0, "filter_coeff_12": 0,
                "filter_coeff_20": 1, "filter_coeff_21": 2, "filter_coeff_22": 1
            },
            "params": {
                "filter_div_shift": 0, "filter_rounding": 0,
                "clip_enable": 0, "clip_min": 0, "clip_max": 255
            }
        },
        "laplacian": {
            "description": "拉普拉斯边缘检测",
            "coeffs": {
                "filter_coeff_00": 0, "filter_coeff_01": -1, "filter_coeff_02": 0,
                "filter_coeff_10": -1, "filter_coeff_11": 4, "filter_coeff_12": -1,
                "filter_coeff_20": 0, "filter_coeff_21": -1, "filter_coeff_22": 0
            },
            "params": {
                "filter_div_shift": 0, "filter_rounding": 0,
                "clip_enable": 0, "clip_min": 0, "clip_max": 255
            }
        }
    }
    return presets

def create_filter3x3_config(preset_name: str, width: int = 640, height: int = 480) -> Dict:
    """基于预设创建滤波器配置"""
    presets = get_preset_filters()
    
    if preset_name not in presets:
        available = list(presets.keys())
        raise ValueError(f"未知预设: {preset_name}. 可用预设: {available}")
    
    preset = presets[preset_name]
    
    config = {
        "registers": {
            "in_width": {"value": width, "min": 1, "max": 4096, "bits": 12, "random_enable": False, "description": "输入图像宽度"},
            "in_height": {"value": height, "min": 1, "max": 4096, "bits": 12, "random_enable": False, "description": "输入图像高度"}
        }
    }
    
    # 添加滤波器系数
    for coeff_name, coeff_value in preset["coeffs"].items():
        config["registers"][coeff_name] = {
            "value": coeff_value,
            "min": -128,
            "max": 127,
            "bits": 8,
            "random_enable": True,
            "description": f"滤波器系数[{coeff_name[-2]},{coeff_name[-1]}]"
        }
    
    # 添加处理参数
    for param_name, param_value in preset["params"].items():
        if param_name in ["filter_div_shift"]:
            min_val, max_val, bits = 0, 15, 4
        elif param_name in ["filter_rounding", "clip_min", "clip_max"]:
            min_val, max_val, bits = 0, 255, 8
        elif param_name in ["clip_enable"]:
            min_val, max_val, bits = 0, 1, 1
        else:
            min_val, max_val, bits = 0, 255, 8
        
        config["registers"][param_name] = {
            "value": param_value,
            "min": min_val,
            "max": max_val,
            "bits": bits,
            "random_enable": param_name != "clip_enable",
            "description": {
                "filter_div_shift": "滤波器归一化移位(2^shift)",
                "filter_rounding": "滤波器舍入值",
                "clip_enable": "输出裁剪使能(0=禁用,1=启用)",
                "clip_min": "输出最小值裁剪",
                "clip_max": "输出最大值裁剪"
            }.get(param_name, "处理参数")
        }
    
    return config

def save_filter3x3_config(config: Dict, output_path: str):
    """保存滤波器配置到文件"""
    Path(output_path).parent.mkdir(parents=True, exist_ok=True)
    
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(config, f, indent=2, ensure_ascii=False)
    
    print(f"滤波器配置已保存到: {output_path}")

# 预设滤波器配置生成器
def generate_preset_configs(output_dir: str = "data"):
    """生成所有预设滤波器配置"""
    output_path = Path(output_dir)
    output_path.mkdir(exist_ok=True)
    
    presets = get_preset_filters()
    
    for preset_name, preset_info in presets.items():
        config = create_filter3x3_config(preset_name, 640, 480)
        
        # 添加预设信息
        config["_preset_info"] = {
            "name": preset_name,
            "description": preset_info["description"],
            "type": "3x3_spatial_filter"
        }
        
        output_file = output_path / f"filter3x3_{preset_name}_config.json"
        save_filter3x3_config(config, str(output_file))
    
    print(f"已生成 {len(presets)} 个预设滤波器配置到 {output_dir}")

if __name__ == "__main__":
    # 生成预设配置
    generate_preset_configs("data")
    
    # 测试配置解析
    test_config = "data/filter3x3_smooth_config.json"
    try:
        config = parse_filter3x3_config(test_config)
        errors = validate_filter3x3_registers(config['registers'])
        
        if errors:
            print("配置验证错误:")
            for error in errors:
                print(f"  - {error}")
        else:
            print(f"✅ 配置验证通过: {test_config}")
            
    except Exception as e:
        print(f"配置测试失败: {e}")