#!/usr/bin/env python3
"""
3x3滤波器Python处理脚本 - 修正版本
支持配置文件加载、图像处理和结果保存
"""

import argparse
import sys
import numpy as np
from pathlib import Path

# 添加项目根目录到Python路径
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

from python.reference.filter3x3_fixed import Filter3x3Config, Filter3x3Processor
from python.tools.filter3x3_utils import parse_filter3x3_config, validate_filter3x3_registers
from python.reference.image_io import load_image_from_meta, load_pgm_ascii
from python.reference.metrics import psnr

def load_pgm_simple(path: str) -> np.ndarray:
    """简化版PGM加载函数"""
    with open(path, 'r') as f:
        magic = f.readline().strip()
        if magic != 'P2':
            raise ValueError("Only P2 ASCII PGM supported")
        
        # 跳过注释
        line = f.readline().strip()
        while line.startswith('#'):
            line = f.readline().strip()
        
        # 读取尺寸
        wh = line.split()
        if len(wh) != 2:
            wh += f.readline().strip().split()
        w, h = map(int, wh[:2])
        
        # 读取最大值
        maxval = int(f.readline().strip())
        
        # 读取像素数据
        vals = []
        for token in f.read().split():
            vals.append(int(token))
        
        arr = np.array(vals, dtype=np.uint8)
        arr = arr.reshape(h, w)
        
        return arr

def apply_filter3x3_to_image(config_path: str, input_path: str, output_path: str) -> bool:
    """应用3x3滤波器到图像 - 修正版本"""
    try:
        print(f"加载配置文件: {config_path}")
        config_data = parse_filter3x3_config(config_path)
        
        # 验证配置
        errors = validate_filter3x3_registers(config_data['registers'])
        if errors:
            print("配置验证错误:")
            for error in errors:
                print(f"  ❌ {error}")
            return False
        
        # 创建配置对象
        config = Filter3x3Config()
        config.load_from_json(config_path)
        
        print(f"加载输入图像: {input_path}")
        try:
            # 首先尝试使用图像元数据文件
            meta_path = input_path.replace('.pgm', '_meta.json')
            if Path(meta_path).exists():
                image = load_image_from_meta(meta_path)
                print(f"使用元数据文件加载图像: {meta_path}")
            else:
                # 直接加载PGM文件
                image = load_pgm_simple(input_path)
                print(f"直接加载PGM文件: {input_path}")
        except Exception as e:
            print(f"加载失败，尝试简化加载: {e}")
            image = load_pgm_simple(input_path)
        
        print(f"图像尺寸: {image.shape}")
        print(f"配置尺寸: {config.in_width}x{config.in_height}")
        
        # 验证尺寸匹配
        if image.shape[1] != config.in_width or image.shape[0] != config.in_height:
            print(f"⚠️  图像尺寸与配置不匹配，使用实际图像尺寸")
            config.in_width = image.shape[1]
            config.in_height = image.shape[0]
        
        # 应用滤波器
        print("应用3x3滤波器...")
        processor = Filter3x3Processor(config)
        
        # 显示滤波器信息
        print("滤波器系数:")
        print(config.coeff)
        print(f"div_shift: {config.div_shift}, rounding: {config.rounding}")
        print(f"clip: [{config.clip_min}, {config.clip_max}] (enable: {config.clip_enable})")
        
        result = processor.apply_filter3x3(image)
        
        # 保存输出
        print(f"保存输出图像: {output_path}")
        Path(output_path).parent.mkdir(parents=True, exist_ok=True)
        
        with open(output_path, 'w') as f:
            f.write("P2\n")
            f.write(f"{result.shape[1]} {result.shape[0]}\n")
            f.write("255\n")
            
            for row in result:
                for pixel in row:
                    f.write(f"{pixel} ")
                f.write("\n")
        
        # 计算PSNR（如果输入和输出尺寸相同）
        if image.shape == result.shape:
            psnr_value = psnr(image, result)
            print(f"PSNR: {psnr_value:.2f} dB")
        
        print("✅ 3x3滤波处理完成")
        return True
        
    except Exception as e:
        print(f"❌ 处理失败: {e}")
        import traceback
        traceback.print_exc()
        return False

def main():
    parser = argparse.ArgumentParser(description='3x3滤波器处理工具 - 修正版本')
    parser.add_argument('--config', required=True, help='配置文件路径')
    parser.add_argument('--input', required=True, help='输入图像路径')
    parser.add_argument('--output', required=True, help='输出图像路径')
    parser.add_argument('--psnr', action='store_true', help='计算PSNR')
    
    args = parser.parse_args()
    
    print("=== 3x3滤波器处理工具 (修正版本) ===")
    
    success = apply_filter3x3_to_image(args.config, args.input, args.output)
    
    if success:
        print("\n🎉 处理成功完成！")
        return 0
    else:
        print("\n❌ 处理失败！")
        return 1

if __name__ == '__main__':
    sys.exit(main())