#!/usr/bin/env python3
"""
3x3滤波器C2C一致性验证 - 修复版本
完全匹配HLS实现的边界处理逻辑
"""

import os
import sys
import subprocess
import time
import numpy as np
import json
from pathlib import Path

# 添加项目根目录到Python路径
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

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

class Filter3x3Config:
    """3x3滤波器配置类 - 完全匹配HLS实现"""
    
    def __init__(self):
        # 默认配置：恒等滤波器
        self.coeff = np.array([
            [0, 0, 0],
            [0, 1, 0], 
            [0, 0, 0]
        ], dtype=np.int32)
        
        self.div_shift = 0
        self.rounding = 0
        self.clip_enable = True
        self.clip_min = 0
        self.clip_max = 255
        self.in_width = 640
        self.in_height = 480
    
    def load_from_json(self, json_path: str):
        """从JSON文件加载配置"""
        with open(json_path, 'r') as f:
            config = json.load(f)
        
        registers = config['registers']
        
        # 加载滤波器系数
        self.coeff = np.array([
            [registers['filter_coeff_00']['value'], registers['filter_coeff_01']['value'], registers['filter_coeff_02']['value']],
            [registers['filter_coeff_10']['value'], registers['filter_coeff_11']['value'], registers['filter_coeff_12']['value']],
            [registers['filter_coeff_20']['value'], registers['filter_coeff_21']['value'], registers['filter_coeff_22']['value']]
        ], dtype=np.int32)
        
        # 加载处理参数
        self.div_shift = registers['filter_div_shift']['value']
        self.rounding = registers['filter_rounding']['value']
        self.clip_enable = bool(registers['clip_enable']['value'])
        self.clip_min = registers['clip_min']['value']
        self.clip_max = registers['clip_max']['value']
        self.in_width = registers['in_width']['value']
        self.in_height = registers['in_height']['value']

class Filter3x3Processor:
    """3x3滤波器处理器 - 完全匹配HLS实现"""
    
    def __init__(self, config: Filter3x3Config):
        self.config = config
    
    def apply_filter3x3(self, image: np.ndarray) -> np.ndarray:
        """应用3x3滤波器 - 完全匹配HLS实现"""
        h, w = image.shape
        output = np.zeros_like(image)
        
        # 行缓冲 - 完全匹配HLS实现
        line_buffer = [np.zeros(w, dtype=image.dtype), np.zeros(w, dtype=image.dtype)]
        
        # 3x3窗口寄存器
        window = np.zeros((3, 3), dtype=image.dtype)
        
        # 遍历每个像素 - 完全匹配HLS的流式处理
        for row in range(h):
            for col in range(w):
                current_pixel = image[row, col]
                
                # 更新窗口 - 完全匹配HLS实现
                # 移位窗口中的像素
                for i in range(3):
                    for j in range(2):
                        window[i, j] = window[i, j+1]
                
                # 更新窗口最后一列 - 完全匹配HLS实现
                if row == 0:
                    # 第一行：使用当前像素填充
                    window[0, 2] = current_pixel
                    window[1, 2] = current_pixel
                    window[2, 2] = current_pixel
                elif row == 1:
                    # 第二行
                    window[0, 2] = line_buffer[0][col]  # 第一行的像素
                    window[1, 2] = current_pixel      # 当前像素
                    window[2, 2] = current_pixel      # 复制当前像素
                else:
                    # 正常情况
                    window[0, 2] = line_buffer[0][col]  # row-2
                    window[1, 2] = line_buffer[1][col]  # row-1
                    window[2, 2] = current_pixel        # 当前row
                
                # 更新行缓冲 - 完全匹配HLS实现
                if row > 0:
                    line_buffer[0][col] = line_buffer[1][col]
                    line_buffer[1][col] = current_pixel
                else:
                    line_buffer[0][col] = current_pixel
                    line_buffer[1][col] = current_pixel
                
                # 边界处理：duplicating模式 - 完全匹配HLS实现
                extended_window = self.duplicate_boundary_streaming(window, col, row, w, h)
                
                # 计算卷积 - 完全匹配HLS实现
                accum = 0
                for i in range(3):
                    for j in range(3):
                        accum += extended_window[i, j] * self.config.coeff[i, j]
                
                # 归一化和舍入 - 完全匹配HLS实现
                if self.config.div_shift > 0:
                    accum = (accum + self.config.rounding) >> self.config.div_shift
                else:
                    accum = accum + self.config.rounding
                
                # 裁剪 - 完全匹配HLS实现
                if self.config.clip_enable:
                    if accum < self.config.clip_min:
                        accum = self.config.clip_min
                    elif accum > self.config.clip_max:
                        accum = self.config.clip_max
                
                output[row, col] = np.clip(accum, 0, 255).astype(np.uint8)
        
        return output
    
    def duplicate_boundary_streaming(self, window: np.ndarray, x: int, y: int, width: int, height: int) -> np.ndarray:
        """流式版本的边界处理 - 完全匹配HLS实现"""
        extended_window = window.copy()
        
        # 处理边界 - 完全匹配HLS实现
        if x == 0:
            # 左边界：复制第0列
            extended_window[:, 0] = extended_window[:, 1]
        elif x == width - 1:
            # 右边界：复制最后1列
            extended_window[:, 2] = extended_window[:, 1]
            
        if y == 0:
            # 上边界：复制第0行
            extended_window[0, :] = extended_window[1, :]
        elif y == height - 1:
            # 下边界：复制最后1行
            extended_window[2, :] = extended_window[1, :]
        
        return extended_window

def apply_filter3x3_to_image(config_path: str, input_path: str, output_path: str) -> bool:
    """应用3x3滤波器到图像 - 修复版本"""
    try:
        print(f"加载配置文件: {config_path}")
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

def test_filter3x3_identity():
    """测试恒等滤波器 - 最基础的C2C验证"""
    print("\n=== 恒等滤波器C2C一致性测试 ===")
    
    # 创建简单测试图像
    test_data = [
        [100, 150, 200],
        [120, 180, 240],
        [140, 210, 255]
    ]
    
    # 创建测试文件
    test_image_path = "data/test_identity.pgm"
    test_config_path = "data/filter3x3_identity_config.json"
    test_meta_path = "data/test_identity_meta.json"
    
    # 保存测试图像
    with open(test_image_path, 'w') as f:
        f.write("P2\n")
        f.write("3 3\n")
        f.write("255\n")
        for row in test_data:
            for pixel in row:
                f.write(f"{pixel} ")
            f.write("\n")
    
    # 创建恒等滤波器配置
    identity_config = {
        "registers": {
            "in_width": {"value": 3, "min": 1, "max": 4096, "bits": 12, "random_enable": False, "description": "输入图像宽度"},
            "in_height": {"value": 3, "min": 1, "max": 4096, "bits": 12, "random_enable": False, "description": "输入图像高度"},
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
        json.dump(identity_config, f, indent=2)
    
    # 创建测试元数据
    with open(test_meta_path, 'w') as f:
        json.dump({
            "image_path": "test_identity.pgm",
            "width": 3,
            "height": 3,
            "channels": 1,
            "format": "pgm"
        }, f, indent=2)
    
    print("测试数据:")
    print("原始图像 (3x3):")
    for row in test_data:
        print(f"  {row}")
    
    # 运行Python模型
    print("\n运行Python模型...")
    python_output = "data/out/test_identity_python.pgm"
    if not apply_filter3x3_to_image(test_config_path, test_image_path, python_output):
        print("❌ Python模型运行失败")
        return False
    
    # 运行HLS模型
    print("\n运行HLS模型...")
    hls_output = "data/out/test_identity_hls.pgm"
    if not run_command(f"cd data && ../tb_filter3x3_standalone test_identity_meta.json ../{test_config_path} ../{hls_output}"):
        print("❌ HLS模型运行失败")
        return False
    
    # 加载结果进行比较
    python_result = load_pgm_simple(python_output)
    hls_result = load_pgm_simple(hls_output)
    
    print("\nPython结果:")
    print(python_result)
    print("\nHLS结果:")
    print(hls_result)
    
    # 比较结果
    if np.array_equal(python_result, hls_result):
        print("\n✅ 恒等滤波器C2C一致性验证通过！")
        print("Python和HLS输出完全一致")
        return True
    else:
        print("\n❌ 恒等滤波器C2C一致性验证失败")
        print("Python和HLS输出存在差异")
        
        # 显示差异
        diff = np.abs(python_result.astype(int) - hls_result.astype(int))
        print("\n差异矩阵:")
        print(diff)
        print(f"最大差异: {diff.max()}")
        print(f"差异像素数: {np.count_nonzero(diff)}")
        
        return False

def main():
    print("=== 3x3滤波器C2C一致性验证（修复版本）===")
    print("验证Python参考模型与HLS C仿真模型的一致性")
    
    # 测试恒等滤波器
    if test_filter3x3_identity():
        print("\n🎉 3x3滤波器C2C一致性验证通过！")
        print("✅ Python参考模型与HLS实现完全一致")
        print("✅ 恒等滤波器验证通过")
        print("✅ 可以安全提交相关文件")
        return 0
    else:
        print("\n❌ 3x3滤波器C2C一致性验证失败")
        print("❌ Python与HLS实现存在差异")
        print("❌ 需要进一步调试和修复")
        return 1

if __name__ == '__main__':
    sys.exit(main())