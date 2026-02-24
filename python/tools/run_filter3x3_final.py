#!/usr/bin/env python3
"""
3x3滤波器Python处理脚本 - 最终修复版本
完全匹配HLS实现的流式处理逻辑
"""

import argparse
import sys
import numpy as np
from pathlib import Path

# 添加项目根目录到Python路径
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

from python.reference.filter3x3_final import Filter3x3Config, Filter3x3Processor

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
    """应用3x3滤波器到图像 - 最终修复版本"""
    try:
        print(f"加载配置文件: {config_path}")
        import json
        with open(config_path, 'r') as f:
            config_data = json.load(f)
        
        # 创建配置对象
        config = Filter3x3Config()
        config.load_from_json(config_path)
        
        print(f"加载输入图像: {input_path}")
        image = load_pgm_simple(input_path)
        if image is None:
            print(f"❌ 无法加载图像: {input_path}")
            return False
        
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
        
        print("✅ 3x3滤波处理完成")
        return True
        
    except Exception as e:
        print(f"❌ 处理失败: {e}")
        import traceback
        traceback.print_exc()
        return False

def main():
    parser = argparse.ArgumentParser(description='3x3滤波器处理工具 - 最终修复版本')
    parser.add_argument('--config', required=True, help='配置文件路径')
    parser.add_argument('--input', required=True, help='输入图像路径')
    parser.add_argument('--output', required=True, help='输出图像路径')
    parser.add_argument('--psnr', action='store_true', help='计算PSNR')
    
    args = parser.parse_args()
    
    print("=== 3x3滤波器处理工具 (最终修复版本) ===")
    
    success = apply_filter3x3_to_image(args.config, args.input, args.output)
    
    if success:
        print("\n🎉 处理成功完成！")
        return 0
    else:
        print("\n❌ 处理失败！")
        return 1

if __name__ == '__main__':
    sys.exit(main())