## ADDED Requirements

### Requirement: 裁剪窗口配置与输出
系统 SHALL 支持在输入帧上按配置窗口（x, y, w, h）进行裁剪，输出为裁剪后的像素流，分辨率为 w×h。

#### Scenario: 合法窗口裁剪
- **WHEN** 输入帧分辨率为 H×W，配置窗口满足 0 ≤ x < W、0 ≤ y < H、1 ≤ w ≤ W−x、1 ≤ h ≤ H−y
- **THEN** 输出帧分辨率为 h×w，像素内容与输入在该窗口内逐像素一致

### Requirement: AXI4-Stream 握手信号
系统 MUST 在输出流第一像素置 tuser（SOF），在每行最后一个像素置 tlast（EOL），其余像素 tuser=0。

#### Scenario: SOF/EOL 语义正确
- **WHEN** 配置窗口合法，且输入按帧开始处置 tuser、行末置 tlast
- **THEN** 输出第一像素 tuser=1，且每行第 w 像素 tlast=1，其他像素 tuser=tlast=0

### Requirement: 越界配置处理
系统 SHALL 夹取越界的裁剪窗口到输入帧合法范围，或拒绝配置并报错；默认行为为边界夹取。

#### Scenario: 越界参数自动夹取
- **WHEN** 配置窗口超出输入帧边界（如 x+w>W 或 y+h>H）
- **THEN** 系统将窗口夹取到合法范围，并按夹取后的窗口输出；同时记录一次越界事件计数

### Requirement: Python 参考模型一致性
系统 MUST 提供 Python 参考实现，输出与 HLS 实现在像素值上 bit-true（或在约定容差内）一致。

#### Scenario: C2C 验证通过
- **WHEN** 使用相同输入帧与配置窗口运行 Python 参考与 HLS 内核
- **THEN** 二者输出逐像素一致；若使用容差，均在容差内
