## Context

目标是以 HLS 实现一个可复用的 ISP 闭环 demo，并以 Python 参考模型做 C2C 验证。本文聚焦于裁剪（crop）模块的设计与落地：在 AXI4-Stream 视频流下，对输入帧按配置窗口进行裁剪，输出新的、分辨率更小的像素流。裁剪作为独立子模块，便于与 scaler 等后续能力组合。

## Goals / Non-Goals

**Goals:**
- 在 AXI4-Stream 视频接口下实现流式裁剪，II=1 连续输出
- 通过 AXI4-Lite/配置结构体设置 crop 窗口（x, y, w, h）
- 正确产生裁剪后帧的 tuser（SOF）与 tlast（EOL）握手信号
- 提供 Python 参考模型（NumPy）与比对脚本，支撑 C2C 验证

**Non-Goals:**
- 不实现缩放与重采样（仅裁剪）
- 不处理非标准视频协议扩展（仅 AXI4-Stream 常见握手）
- 不涉及 DMA/帧缓冲管理（流式直通设计）

## Decisions

- 接口与协议：采用 hls::stream<ap_axiu<PIXW,...>> 封装像素与控制信号（tuser/tlast），in/out 都为视频流
- 计数器策略：在输入流上维护 (x_cnt, y_cnt)；在进入裁剪窗内时开始产生输出流，并在每行末端产生 tlast
- SOF/EOL 定义：输出第一像素置 tuser；每行第 crop_w 像素置 tlast
- 容错与边界：若配置窗超出输入帧边界，以 min/max 夹取并记录异常计数（作为未来扩展）
- 固定点：像素位宽（RAW/RGB/YUV）与控制参数使用整数；本模块不涉及像素算术，只做选择与转发
- Python 参考：使用 NumPy 对 H×W×C 或 H×W 数组进行切片；参考模型与 HLS 行为一致（左上坐标、宽高）

## Risks / Trade-offs

- [输入协议不一致] → 通过单元测试与仿真确认 tuser/tlast 语义，与系统使用的 AXI4-Stream Video 约定一致
- [窗口越界] → 在设计中加入边界夹取策略，或要求上层配置保证合法；在任务阶段加入配置合法性检查
- [多像素打包位宽] → 将 PIXW 作为模板参数；在后续整合阶段根据颜色格式统一位宽与打包规则

## 寄存器元数据验证框架

### 设计目标
- 标准化寄存器配置格式，包含完整的元数据信息
- 在Python模型中实现配置合理性验证
- 支持智能随机化，自动生成有效的测试参数
- 确保Python/HLS模型配置一致性

### 核心组件

#### 1. 增强JSON格式
```json
{
  "registers": {
    "in_width": {
      "value": 10,
      "min": 1,
      "max": 10,
      "bits": 14,
      "random_enable": true,
      "description": "输入图像宽度"
    },
    "x": {
      "value": 2,
      "min": 0,
      "max": 8,
      "bits": 14,
      "random_enable": true,
      "description": "裁剪起始X坐标"
    }
  }
}
```

#### 2. RegisterConfigValidator类
- **范围检查**：验证value在[min, max]范围内
- **位宽验证**：确保数值不超过指定位宽能表示的最大值
- **约束检查**：验证crop参数边界约束（x+w ≤ in_width，y+h ≤ in_height）
- **智能随机化**：带100次重试的约束满足机制

#### 3. HLS配置解析
- 使用nlohmann/json库解析增强JSON格式
- 支持寄存器元数据验证
- 保持与Python模型完全一致的配置语义

## HLS编译流程集成

### 设计目标
- 确保HLS代码改动后自动重新编译
- 提供标准化的编译流程
- 集成到端到端测试框架中

### 核心组件

#### 1. 编译脚本（scripts/compile_hls_testbench.sh）
- **依赖检查**：验证g++编译器和nlohmann/json库
- **智能清理**：自动清理旧的编译文件
- **并行编译**：支持多个测试平台同时编译
- **结果验证**：编译完成后验证可执行文件完整性

#### 2. 编译检查机制
- **时间戳检查**：比较源文件和二进制文件的修改时间
- **增量编译**：仅在代码改动时触发重新编译
- **错误处理**：提供详细的编译错误信息和解决建议

#### 3. 测试流程集成
- **自动编译**：run_enhanced_test_with_compile.py在测试前自动检查编译状态
- **编译报告**：生成详细的编译过程和结果报告
- **回退机制**：编译失败时提供清晰的错误诊断

### 编译流程步骤

1. **依赖检查**：验证编译环境和必要库文件
2. **文件清理**：移除旧的编译输出文件
3. **源码编译**：使用g++编译HLS测试平台
4. **结果验证**：检查生成的可执行文件
5. **功能测试**：验证编译后的程序能正常运行

### 使用方式

```bash
# 编译HLS测试平台
./scripts/compile_hls_testbench.sh

# 运行完整测试流程（包含自动编译检查）
python3 python/tools/run_enhanced_test_with_compile.py

# 清理编译文件
./scripts/compile_hls_testbench.sh --clean
```

## 接口定义

### AXI4-Stream 视频接口
```cpp
// 像素数据类型（24-bit 示例）
static const int PIXW = 24;
typedef ap_axiu<PIXW, 1, 1, 1> axis_t;

// 模块接口
void isp_crop(
    hls::stream<axis_t>& in,      // 输入视频流
    hls::stream<axis_t>& out,     // 输出视频流
    int in_width, int in_height,  // 输入帧尺寸
    int crop_x, int crop_y,       // 裁剪窗口左上角
    int crop_w, int crop_h        // 裁剪窗口宽高
);
```

### 配置接口（AXI4-Lite）
```cpp
#pragma HLS interface s_axilite port=in_width bundle=CTRL
#pragma HLS interface s_axilite port=in_height bundle=CTRL
#pragma HLS interface s_axilite port=crop_x bundle=CTRL
#pragma HLS interface s_axilite port=crop_y bundle=CTRL
#pragma HLS interface s_axilite port=crop_w bundle=CTRL
#pragma HLS interface s_axilite port=crop_h bundle=CTRL
#pragma HLS interface s_axilite port=return bundle=CTRL
```

## 测试策略

### 端到端测试流程
1. **配置验证**：使用validate_registers_enhanced.py验证JSON配置
2. **智能随机化**：自动生成符合约束的测试参数
3. **Python模型执行**：运行参考模型生成基准输出
4. **HLS模型执行**：编译并运行HLS测试平台
5. **C2C比对**：逐像素比较两个模型的输出结果

### 验证覆盖
- **功能测试**：基本crop功能正确性
- **边界测试**：边缘情况和极限参数
- **随机测试**：大量随机参数组合验证
- **一致性测试**：软硬件模型功能等价性
- **回归测试**：配置格式变更后的兼容性

## 性能目标

- **吞吐率**：II=1，每个时钟周期处理一个像素
- **延迟**：流式处理，无帧级缓存
- **资源**：逻辑资源占用最小化，适合FPGA实现
- **频率**：目标时钟频率 >= 200MHz（具体取决于器件）

## 后续扩展

- **多模块集成**：与scaler、色彩空间转换等模块组合
- **AXI4-Lite配置**：实现运行时参数配置接口
- **DMA集成**：支持帧缓冲和DMA传输
- **性能优化**：流水线优化和资源利用率提升