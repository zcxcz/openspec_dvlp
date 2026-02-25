#!/usr/bin/env python3
"""
3x3滤波器Python参考模型
支持可配置滤波器系数和多种边界处理方式
"""

import numpy as np
from typing import Dict, Tuple, Optional
import json
from pathlib import Path

class Filter3x3Config:
    """3x3滤波器配置类"""
    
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
    
    def save_to_json(self, json_path: str):
        """保存配置到JSON文件"""
        config = {
            "registers": {
                "in_width": {"value": self.in_width, "min": 1, "max": 4096, "bits": 12, "random_enable": False, "description": "输入图像宽度"},
                "in_height": {"value": self.in_height, "min": 1, "max": 4096, "bits": 12, "random_enable": False, "description": "输入图像高度"},
                "filter_coeff_00": {"value": int(self.coeff[0,0]), "min": -128, "max": 127, "bits": 8, "random_enable": True, "description": "滤波器系数[0,0]"},
                "filter_coeff_01": {"value": int(self.coeff[0,1]), "min": -128, "max": 127, "bits": 8, "random_enable": True, "description": "滤波器系数[0,1]"},
                "filter_coeff_02": {"value": int(self.coeff[0,2]), "min": -128, "max": 127, "bits": 8, "random_enable": True, "description": "滤波器系数[0,2]"},
                "filter_coeff_10": {"value": int(self.coeff[1,0]), "min": -128, "max": 127, "bits": 8, "random_enable": True, "description": "滤波器系数[1,0]"},
                "filter_coeff_11": {"value": int(self.coeff[1,1]), "min": -128, "max": 127, "bits": 8, "random_enable": True, "description": "滤波器系数[1,1]中心系数"},
                "filter_coeff_12": {"value": int(self.coeff[1,2]), "min": -128, "max": 127, "bits": 8, "random_enable": True, "description": "滤波器系数[1,2]"},
                "filter_coeff_20": {"value": int(self.coeff[2,0]), "min": -128, "max": 127, "bits": 8, "random_enable": True, "description": "滤波器系数[2,0]"},
                "filter_coeff_21": {"value": int(self.coeff[2,1]), "min": -128, "max": 127, "bits": 8, "random_enable": True, "description": "滤波器系数[2,1]"},
                "filter_coeff_22": {"value": int(self.coeff[2,2]), "min": -128, "max": 127, "bits": 8, "random_enable": True, "description": "滤波器系数[2,2]"},
                "filter_div_shift": {"value": self.div_shift, "min": 0, "max": 15, "bits": 4, "random_enable": True, "description": "滤波器归一化移位(2^shift)"},
                "filter_rounding": {"value": self.rounding, "min": 0, "max": 255, "bits": 8, "random_enable": True, "description": "滤波器舍入值"},
                "clip_enable": {"value": int(self.clip_enable), "min": 0, "max": 1, "bits": 1, "random_enable": False, "description": "输出裁剪使能(0=禁用,1=启用)"},
                "clip_min": {"value": self.clip_min, "min": 0, "max": 255, "bits": 8, "random_enable": False, "description": "输出最小值裁剪"},
                "clip_max": {"value": self.clip_max, "min": 0, "max": 255, "bits": 8, "random_enable": False, "description": "输出最大值裁剪"}
            }
        }
        
        with open(json_path, 'w') as f:
            json.dump(config, f, indent=2, ensure_ascii=False)

class Filter3x3Processor:
    """3x3滤波器处理器"""
    
    def __init__(self, config: Optional[Filter3x3Config] = None):
        self.config = config or Filter3x3Config()
    
    def duplicate_boundary(self, image: np.ndarray, x: int, y: int) -> np.ndarray:
        """duplicating边界处理方式"""
        h, w = image.shape
        
        # 获取3x3窗口，处理边界
        window = np.zeros((3, 3), dtype=image.dtype)
        
        for i in range(3):
            for j in range(3):
                # 计算图像坐标
                img_y = y + i - 1
                img_x = x + j - 1
                
                # 边界处理：duplicating
                if img_y < 0:
                    img_y = 0
                elif img_y >= h:
                    img_y = h - 1
                    
                if img_x < 0:
                    img_x = 0
                elif img_x >= w:
                    img_x = w - 1
                
                window[i, j] = image[img_y, img_x]
        
        return window
    
    def apply_filter3x3(self, image: np.ndarray) -> np.ndarray:
        """应用3x3滤波器"""
        h, w = image.shape
        output = np.zeros_like(image)
        
        # 确保配置尺寸与实际图像匹配
        if self.config.in_width != w or self.config.in_height != h:
            print(f"警告：配置尺寸({self.config.in_width}x{self.config.in_height})与图像尺寸({w}x{h})不匹配，使用图像尺寸")
        
        # 遍历每个像素
        for y in range(h):
            for x in range(w):
                # 获取3x3窗口
                window = self.duplicate_boundary(image, x, y)
                
                # 计算卷积
                accum = 0
                for i in range(3):
                    for j in range(3):
                        accum += window[i, j] * self.config.coeff[i, j]
                
                # 归一化和舍入
                if self.config.div_shift > 0:
                    accum = (accum + self.config.rounding) >> self.config.div_shift
                else:
                    accum = accum + self.config.rounding
                
                # 裁剪
                if self.config.clip_enable:
                    if accum < self.config.clip_min:
                        accum = self.config.clip_min
                    elif accum > self.config.clip_max:
                        accum = self.config.clip_max
                
                output[y, x] = np.clip(accum, 0, 255).astype(np.uint8)
        
        return output
    
    def apply_filter3x3_streaming(self, pixels: np.ndarray) -> np.ndarray:
        """
        流式处理版本，模拟HLS的行缓冲行为
        输入：按行扫描顺序的像素数组
        输出：处理后的像素数组
        """
        h, w = self.config.in_height, self.config.in_width
        output = np.zeros_like(pixels)
        
        # 行缓冲
        line_buffer = [np.zeros(w, dtype=pixels.dtype), np.zeros(w, dtype=pixels.dtype)]
        
        # 3x3窗口寄存器
        window = np.zeros((3, 3), dtype=pixels.dtype)
        
        for row in range(h):
            for col in range(w):
                # 获取当前像素索引
                pixel_idx = row * w + col
                current_pixel = pixels[pixel_idx]
                
                # 更新窗口
                # 移位窗口中的像素
                for i in range(3):
                    for j in range(2):
                        window[i, j] = window[i, j+1]
                
                # 更新窗口最后一列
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
                
                # 更新行缓冲
                if row > 0:
                    line_buffer[0][col] = line_buffer[1][col]
                    line_buffer[1][col] = current_pixel
                else:
                    line_buffer[0][col] = current_pixel
                    line_buffer[1][col] = current_pixel
                
                # 边界处理：duplicating模式
                extended_window = self.duplicate_boundary_streaming(window, col, row, w, h)
                
                # 计算卷积
                accum = 0
                for i in range(3):
                    for j in range(3):
                        accum += extended_window[i, j] * self.config.coeff[i, j]
                
                # 归一化和舍入
                if self.config.div_shift > 0:
                    accum = (accum + self.config.rounding) >> self.config.div_shift
                else:
                    accum = accum + self.config.rounding
                
                # 裁剪
                if self.config.clip_enable:
                    if accum < self.config.clip_min:
                        accum = self.config.clip_min
                    elif accum > self.config.clip_max:
                        accum = self.config.clip_max
                
                output[pixel_idx] = np.clip(accum, 0, 255).astype(np.uint8)
        
        return output
    
    def duplicate_boundary_streaming(self, window: np.ndarray, x: int, y: int, width: int, height: int) -> np.ndarray:
        """流式版本的边界处理"""
        extended_window = window.copy()
        
        # 处理边界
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

def create_preset_filters() -> Dict[str, Filter3x3Config]:
    """创建预设滤波器配置"""
    filters = {}
    
    # 1. 恒等滤波器
    identity = Filter3x3Config()
    filters['identity'] = identity
    
    # 2. 平滑滤波器 (Box Filter)
    smooth = Filter3x3Config()
    smooth.coeff = np.array([
        [1, 1, 1],
        [1, 1, 1],
        [1, 1, 1]
    ], dtype=np.int32)
    smooth.div_shift = 3  # 1/8
    smooth.rounding = 4
    filters['smooth'] = smooth
    
    # 3. 高斯平滑滤波器
    gaussian = Filter3x3Config()
    gaussian.coeff = np.array([
        [1, 2, 1],
        [2, 4, 2],
        [1, 2, 1]
    ], dtype=np.int32)
    gaussian.div_shift = 4  # 1/16
    gaussian.rounding = 8
    filters['gaussian'] = gaussian
    
    # 4. 锐化滤波器
    sharpen = Filter3x3Config()
    sharpen.coeff = np.array([
        [ 0, -1,  0],
        [-1,  5, -1],
        [ 0, -1,  0]
    ], dtype=np.int32)
    sharpen.div_shift = 0
    sharpen.rounding = 0
    filters['sharpen'] = sharpen
    
    # 5. 边缘检测 (Sobel X)
    sobel_x = Filter3x3Config()
    sobel_x.coeff = np.array([
        [-1, 0, 1],
        [-2, 0, 2],
        [-1, 0, 1]
    ], dtype=np.int32)
    sobel_x.div_shift = 0
    sobel_x.rounding = 0
    sobel_x.clip_enable = False  # 允许负值输出
    filters['sobel_x'] = sobel_x
    
    # 6. 边缘检测 (Sobel Y)
    sobel_y = Filter3x3Config()
    sobel_y.coeff = np.array([
        [-1, -2, -1],
        [ 0,  0,  0],
        [ 1,  2,  1]
    ], dtype=np.int32)
    sobel_y.div_shift = 0
    sobel_y.rounding = 0
    sobel_y.clip_enable = False
    filters['sobel_y'] = sobel_y
    
    # 7. 拉普拉斯边缘检测
    laplacian = Filter3x3Config()
    laplacian.coeff = np.array([
        [ 0, -1,  0],
        [-1,  4, -1],
        [ 0, -1,  0]
    ], dtype=np.int32)
    laplacian.div_shift = 0
    laplacian.rounding = 0
    laplacian.clip_enable = False
    filters['laplacian'] = laplacian
    
    return filters

# 测试函数
def test_filter3x3():
    """测试3x3滤波器"""
    print("=== 3x3滤波器测试 ===")
    
    # 创建测试图像
    test_image = np.array([
        [100, 100, 100, 100, 100],
        [100, 200, 200, 200, 100],
        [100, 200, 200, 200, 100],
        [100, 200, 200, 200, 100],
        [100, 100, 100, 100, 100]
    ], dtype=np.uint8)
    
    print("原始图像:")
    print(test_image)
    print()
    
    # 测试预设滤波器
    filters = create_preset_filters()
    
    for name, config in filters.items():
        if name in ['identity', 'smooth', 'gaussian', 'sharpen']:  # 只测试部分滤波器
            processor = Filter3x3Processor(config)
            result = processor.apply_filter3x3(test_image)
            
            print(f"{name}滤波器结果:")
            print(result)
            print(f"系数:\n{config.coeff}")
            print(f"div_shift: {config.div_shift}, rounding: {config.rounding}")
            print()

if __name__ == '__main__':
    test_filter3x3()