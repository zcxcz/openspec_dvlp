## Why

面向图像信号处理（ISP）学习与原型验证，建立一个以 Vitis HLS 为核心的可复用 demo 闭环：从输入 RAW 数据到输出图像的完整流水线，覆盖典型 ISP 子模块的固定点实现与逐像素级的比对验证（C2C）。该闭环可在早期快速评估算法与硬件可综合性，降低集成风险，并为后续 RTL 级联与系统化扩展奠定基础。

> **📋 变更记录提醒**：所有工程改动必须在OpenSpec文档中记录。使用`python3 openspec/tools/change_tracker.py`检查变更状态。

## 近期变更
- 2025-02-21: 新增寄存器元数据验证框架 - 完成所有核心功能
  - 增强JSON格式：添加min/max/bits/random_enable/description字段
  - 实现智能随机化：带约束重试的参数生成
  - 完成C2C验证：Python/HLS模型零误差一致性
  - 验证状态：✅ 配置验证、随机化、端到端测试100%通过

## What Changes

- 引入一个基于 HLS 的 ISP 流水线顶层，采用 AXI4-Stream 数据接口与 AXI4-Lite 控制寄存器
- 逐步实现并集成 ISP 关键子模块：RAW 输入、demosaic、LSC、CCM、Gamma、AWB/AE、NR、EE、Tone Mapping、RGB2YUV、Scaler/Crop、统计模块
- 为每个子模块提供参考 Python 模型与 HLS 固定点实现，统一量化与配置接口
- 构建统一测试平台（testbench），完成 C2C 验证：参考 Python 模型 vs HLS C 内核逐像素比对（bit-accurate）
- 支持 C 仿真与 C/RTL 协同仿真（cosim），验证综合后 RTL 行为与参考一致
- 提供示例数据集（RAW/Bayer），以及评估指标（PSNR/SSIM/直方图统计等）
- 提供脚本化运行与配置文件，支持不同 Bayer 模式、位宽、分辨率与模块开关
- 无破坏性变更；后续 specs 与 design 将详细定义能力与实现方案

## Capabilities

### New Capabilities
- `isp-pipeline`: 顶层 ISP 流水线，AXI4-Stream 输入/输出与 AXI4-Lite 控制
- `demosaic-bayer`: Bayer 去马赛克，边缘自适应/双向插值的固定点实现
- `lens-shading-correction`: 镜头阴影校正，按通道增益图/多项式校正
- `color-correction-matrix`: 颜色校正矩阵（CCM），支持可配置系数与位宽
- `gamma-correction`: Gamma LUT 校正，支持可编程查找表
- `auto-white-balance`: AWB 自动白平衡，灰世界/统计驱动的增益估计
- `auto-exposure`: AE 自动曝光，基于亮度直方图/目标曝光的增益估计
- `noise-reduction`: 去噪（如双边滤波/中值），可配置窗口与系数
- `edge-enhancement`: 边缘增强/锐化，可配置锐度与抑噪参数
- `tone-mapping`: 语调映射（HDR/LDR 映射），全局或局部策略
- `color-convert-rgb2yuv`: RGB→YUV/YCbCr 转换，支持 BT.601/709 系数
- `scaler-crop`: 缩放与裁剪，支持整数/分数缩放与窗口选择
- `stats-engine`: 统计引擎（直方图/均值/3A 统计），供 AWB/AE 等使用
- `axi-stream-io`: AXI4-Stream/AXI4-Lite/HLS IO 封装与握手控制
- `testbench-reference`: 统一验证平台，包含数据集、C2C 比对与指标计算
- `register-metadata`: 寄存器元数据系统（min/max/bits/random_enable/description）
- `config-validation`: 配置验证框架，支持范围/位宽/约束检查
- `smart-randomization`: 智能随机化，带约束重试的参数生成
- `enhanced-json-config`: 增强JSON配置格式，支持寄存器元数据
- `c2c-verification`: 零误差C2C验证，Python/HLS模型一致性保证

### Modified Capabilities
- （无）

## Impact

- 代码与依赖：
  - 新增 HLS C/C++ 固定点实现（ap_int/ap_fixed），以 Vitis HLS 为工具链
  - 可选主机侧 Python（OpenCV/NumPy 等）用于图像 IO 与指标计算（不引入到综合路径）
  - 新增 nlohmann/json 库依赖，支持 HLS 测试台 JSON 配置解析
  - 新增寄存器元数据验证框架，支持配置合理性检查
- 设计与工程结构：
  - 顶层采用 dataflow/pipeline 并行化与线缓冲（line buffer）以支撑实时吞吐
  - 子模块以统一接口/配置抽象，遵循流式处理与逐像素级固定点规则
  - 增强配置系统：标准化 JSON 格式，包含寄存器元数据（min/max/bits/random_enable）
  - 智能随机化：带约束重试的参数生成，确保测试参数有效性
- 验证路径：
  - C2C：参考 Python 模型与 HLS C 内核比对，校验 bit-true/零误差容忍
  - C/RTL cosim：综合后 RTL 与参考输出比对，评估时序与资源
  - 配置验证：Python 模型先验证配置合理性，HLS 模型直接使用验证后配置
  - 约束检查：裁剪参数边界验证，确保 x+w≤width, y+h≤height
- 交付与扩展：
  - 提供数据集与脚本，快速切换分辨率/Bayer 模式/模块开关
  - 增强测试流程：自动化验证→随机化→执行→比对的完整闭环
  - 后续 specs 将细化每个能力的需求与边界；design 将给出详细实现方法与约束
