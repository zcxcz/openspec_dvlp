#!/usr/bin/env python3
"""
3x3滤波器C2C一致性验证 - 详细调试版本
包含像素级比对和差异分析
"""

import os
import sys
import subprocess
import time
import numpy as np
from pathlib import Path

# 添加项目根目录到Python路径
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

from python.tools.filter3x3_utils import create_filter3x3_config
from python.reference.image_io import load_pgm_ascii, save_pgm_ascii

def run_command(cmd, cwd=None):
    """运行命令并返回成功状态"""
    print(f"Running: {cmd}")
    result = subprocess.run(cmd, shell=True, cwd=cwd)
    return result.returncode == 0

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

def compare_images_detailed(ref_path: str, dut_path: str, max_diffs: int = 10):
    """详细比较两个图像文件"""
    try:
        ref_img = load_pgm_simple(ref_path)
        dut_img = load_pgm_simple(dut_path)
        
        if ref_img.shape != dut_img.shape:
            print(f"❌ 图像尺寸不匹配: {ref_img.shape} vs {dut_img.shape}")
            return False
        
        h, w = ref_img.shape
        diff_count = 0
        max_diff = 0
        first_diff_pos = None
        
        print(f"图像尺寸: {h}x{w}")
        print(f"参考图像范围: [{ref_img.min()}, {ref_img.max()}]")
        print(f"DUT图像范围: [{dut_img.min()}, {dut_img.max()}]")
        
        # 查找差异
        for y in range(h):
            for x in range(w):
                diff = abs(int(ref_img[y, x]) - int(dut_img[y, x]))
                if diff > 0:
                    diff_count += 1
                    if diff > max_diff:
                        max_diff = diff
                    if first_diff_pos is None:
                        first_diff_pos = (x, y)
                    
                    if diff_count <= max_diffs:
                        print(f"差异 #{diff_count}: 位置({x},{y}) 参考={ref_img[y,x]} DUT={dut_img[y,x]} 差值={diff}")
        
        print(f"\n总差异像素数: {diff_count}")
        print(f"最大差值: {max_diff}")
        if first_diff_pos:
            print(f"第一个差异位置: {first_diff_pos}")
        
        if diff_count == 0:
            print("✅ 图像完全一致！")
            return True
        else:
            print(f"❌ 发现 {diff_count} 个差异像素")
            return False
            
    except Exception as e:
        print(f"图像比较失败: {e}")
        return False

def debug_filter3x3_identity():
    """调试恒等滤波器 - 最简单的测试用例"""
    print("\n=== 恒等滤波器详细调试 ===")
    
    # 创建简单测试图像
    test_data = [
        [100, 100, 100, 100, 100],
        [100, 200, 200, 200, 100],
        [100, 200, 200, 200, 100],
        [100, 200, 200, 200, 100],
        [100, 100, 100, 100, 100]
    ]
    
    # 创建测试图像文件
    test_image_path = "data/test_debug.pgm"
    test_config_path = "data/filter3x3_debug_config.json"
    
    # 保存测试图像
    with open(test_image_path, 'w') as f:
        f.write("P2\n")
        f.write("5 5\n")
        f.write("255\n")
        for row in test_data:
            for pixel in row:
                f.write(f"{pixel} ")
            f.write("\n")
    
    # 创建恒等滤波器配置
    config = {
        "registers": {
            "in_width": {"value": 5, "min": 1, "max": 4096, "bits": 12, "random_enable": False, "description": "输入图像宽度"},
            "in_height": {"value": 5, "min": 1, "max": 4096, "bits": 12, "random_enable": False, "description": "输入图像高度"},
            "filter_coeff_00": {"value": 0, "min": -128, "max": 127, "bits": 8, "random_enable": True, "description": "滤波器系数[0,0]"},
            "filter_coeff_01": {"value": 0, "min": -128, "max": 127, "bits": 8, "random_enable": True, "description": "滤波器系数[0,1]"},
            "filter_coeff_02": {"value": 0, "min": -128, "max": 127, "bits": 8, "random_enable": True, "description": "滤波器系数[0,2]"},
            "filter_coeff_10": {"value": 0, "min": -128, "max": 127, "bits": 8, "random_enable": True, "description": "滤波器系数[1,0]"},
            "filter_coeff_11": {"value": 1, "min": -128, "max": 127, "bits": 8, "random_enable": True, "description": "滤波器系数[1,1]中心系数"},
            "filter_coeff_12": {"value": 0, "min": -128, "max": 127, "bits": 8, "random_enable": True, "description": "滤波器系数[1,2]"},
            "filter_coeff_20": {"value": 0, "min": -128, "max": 127, "bits": 8, "random_enable": True, "description": "滤波器系数[2,0]"},
            "filter_coeff_21": {"value": 0, "min": -128, "max": 127, "bits": 8, "random_enable": True, "description": "滤波器系数[2,1]"},
            "filter_coeff_22": {"value": 0, "min": -128, "max": 127, "bits": 8, "random_enable": True, "description": "滤波器系数[2,2]"},
            "filter_div_shift": {"value": 0, "min": 0, "max": 15, "bits": 4, "random_enable": True, "description": "滤波器归一化移位(2^shift)"},
            "filter_rounding": {"value": 0, "min": 0, "max": 255, "bits": 8, "random_enable": True, "description": "滤波器舍入值"},
            "clip_enable": {"value": 1, "min": 0, "max": 1, "bits": 1, "random_enable": False, "description": "输出裁剪使能(0=禁用,1=启用)"},
            "clip_min": {"value": 0, "min": 0, "max": 255, "bits": 8, "random_enable": False, "description": "输出最小值裁剪"},
            "clip_max": {"value": 255, "min": 0, "max": 255, "bits": 8, "random_enable": False, "description": "输出最大值裁剪"}
        }
    }
    
    with open(test_config_path, 'w') as f:
        json.dump(config, f, indent=2)
    
    # 创建测试元数据
    meta_path = "data/test_debug_meta.json"
    with open(meta_path, 'w') as f:
        json.dump({
            "image_path": "test_debug.pgm",
            "width": 5,
            "height": 5,
            "channels": 1,
            "format": "pgm"
        }, f, indent=2)
    
    print("测试数据:")
    print("原始图像:")
    for row in test_data:
        print(f"  {row}")
    
    # 运行Python模型
    print("\n运行Python模型...")
    python_output = "data/out/test_debug_python.pgm"
    if not run_command(f"PYTHONPATH={project_root} python3 python/tools/run_filter3x3_fixed.py --config {test_config_path} --input {test_image_path} --output {python_output}"):
        print("❌ Python模型运行失败")
        return False
    
    # 运行HLS模型
    print("\n运行HLS模型...")
    hls_output = "data/out/test_debug_hls.pgm"
    if not run_command(f"cd data && ../tb_filter3x3_standalone test_debug_meta.json ../{test_config_path} ../{hls_output}"):
        print("❌ HLS模型运行失败")
        return False
    
    # 详细比较
    print("\n详细比较结果:")
    return compare_images_detailed(python_output, hls_output)

def main():
    print("=== 3x3滤波器C2C一致性详细调试 ===")
    
    # 调试恒等滤波器
    if debug_filter3x3_identity():
        print("\n✅ 恒等滤波器调试通过！")
        return 0
    else:
        print("\n❌ 恒等滤波器调试失败，需要进一步分析")
        return 1

if __name__ == '__main__':
    sys.exit(main())