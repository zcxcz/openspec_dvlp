# 3x3滤波器模块
# 3x3 Filter Module for HLS ISP Demo

## 概述

本模块实现了一个可配置的3x3空间滤波器，支持常见的图像处理操作如平滑、锐化、边缘检测等。滤波器系数可通过寄存器配置，支持多种边界处理方式。

## 特性

- **可配置滤波器系数**: 9个3x3滤波器系数可编程
- **边界处理**: 采用duplicating（复制）方式处理边界像素
- **行缓冲优化**: 使用line buffer缓存机制，输入数据仅需读入一次
- **流式处理**: 支持AXI4-Stream视频接口
- **参数归一化**: 支持移位和舍入操作
- **输出裁剪**: 可配置的输出值范围限制

## 寄存器配置

### 滤波器系数 (9个系数)
```
filter_coeff_00 filter_coeff_01 filter_coeff_02
filter_coeff_10 filter_coeff_11 filter_coeff_12  
filter_coeff_20 filter_coeff_21 filter_coeff_22
```

### 处理参数
- **filter_div_shift**: 滤波器归一化移位值 (2^shift)
- **filter_rounding**: 舍入值，用于四舍五入
- **clip_enable**: 输出裁剪使能
- **clip_min/max**: 输出值范围限制

## 典型滤波器配置

### 平滑滤波器 (Box Filter)
```
1  1  1
1  1  1  × (1/9)
1  1  1
```
配置: 所有系数=1, filter_div_shift=3 (1/8), filter_rounding=4

### 高斯平滑滤波器
```
1  2  1
2  4  2  × (1/16)
1  2  1
```
配置: 系数按权重设置, filter_div_shift=4 (1/16), filter_rounding=8

### 锐化滤波器
```
 0 -1  0
-1  5 -1
 0 -1  0
```
配置: 中心系数=5, 邻域系数=-1, filter_div_shift=0, filter_rounding=0

### 边缘检测 (Sobel X方向)
```
-1  0  1
-2  0  2
-1  0  1
```
配置: 如上设置系数, filter_div_shift=0, filter_rounding=0

## 边界处理策略

采用**duplicating**方式处理边界：
- **左边界**: 复制第1列像素
- **右边界**: 复制最后1列像素  
- **上边界**: 复制第1行像素
- **下边界**: 复制最后1行像素

示例 (3x3窗口在左上角):
```
原始图像 (部分):
[A B C]
[D E F]
[G H I]

3x3窗口在A位置:
[A A B]  <- 左边界复制A
[A A B]  <- 上边界复制第1行
[D D E]  <- 左边界复制D
```

## 实现架构

### 数据流
1. **输入**: AXI4-Stream像素流 (按行输入)
2. **行缓冲**: 缓存前2行数据，构建3行并行访问
3. **窗口生成**: 形成3x3滑动窗口
4. **卷积计算**: 窗口与滤波器系数乘积累加
5. **归一化**: 移位和舍入处理
6. **裁剪**: 可选的输出值范围限制
7. **输出**: AXI4-Stream像素流 (按行输出)

### 资源优化
- **单端口BRAM**: 用于行缓冲存储
- **分布式RAM**: 用于窗口寄存器
- **DSP48E**: 用于乘法累加运算
- **流水线设计**: II=1，每个时钟处理1个像素

## 接口定义

### AXI4-Stream接口
```cpp
hls::stream<axis_t>& in   // 输入像素流
hls::stream<axis_t>& out  // 输出像素流
```

### 配置接口 (AXI4-Lite)
```cpp
// 滤波器系数 (9个)
filter_coeff_00~22: 8位有符号系数
// 处理参数
filter_div_shift: 4位移位值
filter_rounding: 8位舍入值
clip_enable: 1位裁剪使能
clip_min/max: 8位裁剪范围
```

## 性能指标

- **吞吐率**: II=1，每个时钟1个像素
- **延迟**: 行延迟 + 窗口延迟 (约2行)
- **BRAM**: 2×图像宽度 (行缓冲)
- **DSP**: 最多9个乘法器 (可优化)
- **频率**: 目标 >= 200MHz (取决于器件)

## 测试验证

提供完整的测试框架：
- Python参考模型验证
- HLS C仿真验证
- C2C一致性比对
- 多种滤波器配置测试
- 边界条件验证

## 使用示例

```python
# Python参考模型
from filter3x3 import apply_filter3x3

# 配置平滑滤波器
config = {
    'filter_coeff_00': 1, 'filter_coeff_01': 1, 'filter_coeff_02': 1,
    'filter_coeff_10': 1, 'filter_coeff_11': 1, 'filter_coeff_12': 1,
    'filter_coeff_20': 1, 'filter_coeff_21': 1, 'filter_coeff_22': 1,
    'filter_div_shift': 3,
    'filter_rounding': 4,
    'clip_enable': 1,
    'clip_min': 0,
    'clip_max': 255
}

# 应用滤波器
output_image = apply_filter3x3(input_image, config)
```