## 1. 数据与配置

- [x] 1.1 在 data/ 组织测试图像与元数据（已完成，包含image_meta.json）
- [x] 1.2 统一裁剪寄存器配置 JSON（已完成增强版，包含寄存器元数据）
- [x] 1.3 增强JSON格式：添加min/max/bits/random_enable/description字段

## 2. Python 参考与验证

- [x] 2.1 完成 Python 端到端脚本：validate_registers_enhanced.py与run_crop_enhanced.py
- [x] 2.2 增加寄存器验证模块：范围检查、位宽验证、约束检查
- [x] 2.3 实现智能随机化：带约束重试的随机参数生成
- [x] 2.4 完成完整测试流程：run_enhanced_test.py自动化验证

## 3. HLS 仿真与对接

- [x] 3.1 编写增强版 C 仿真 testbench：tb_crop_enhanced.cpp支持JSON解析
- [x] 3.2 集成nlohmann/json库，实现配置验证
- [x] 3.3 运行 C-sim，导出裁剪输出为 PGM格式
- [x] 3.4 完成C2C比对：Python参考vsHLS输出逐像素比对（零误差）

## 4. HLS 编译流程集成

- [x] 4.1 创建HLS编译脚本：scripts/compile_hls_testbench.sh
- [x] 4.2 实现智能编译检查：自动检测代码变更并重新编译
- [x] 4.3 集成到端到端测试：run_enhanced_test_with_compile.py
- [x] 4.4 编译流程验证：确保HLS代码改动后自动重新编译

## 5. RTL 协同仿真与资源

- [ ] 5.1 准备 Vitis HLS 工程脚本与 cosim target
- [ ] 5.2 运行 C/RTL cosim，核对输出一致性
- [ ] 5.3 收集资源/时序报告，记录至设计文档

## 6. 集成与复用

- [ ] 6.1 抽象公共 IO/配置层（AXI4-Lite/JSON→参数映射）
- [ ] 6.2 与后续模块（scaler 等）对接验证接口一致性
- [ ] 6.3 整理执行脚本（Makefile/runner）统一入口

## 近期变更记录

### 2025-02-23: 完成HLS编译流程集成
- ✅ **编译流程自动化** - 新增智能编译检查，代码改动自动触发重新编译
- ✅ **编译脚本创建** - scripts/compile_hls_testbench.sh实现完整编译流程
- ✅ **测试流程增强** - run_enhanced_test_with_compile.py集成编译步骤
- ✅ **编译验证通过** - 完整测试流程验证编译功能正常

### 2025-02-21: 完成寄存器元数据验证框架
- ✅ **状态：已完成** - 所有用户请求的功能均已实现
- ✅ **配置增强** - JSON格式新增min/max/bits/random_enable/description字段
- ✅ **验证框架** - 实现RegisterConfigValidator类，支持多层级验证
- ✅ **智能随机化** - 带约束重试的随机参数生成（100次重试机制）
- ✅ **C2C一致性** - Python与HLS模型零误差比对验证
- ✅ **自动化测试** - run_enhanced_test.py实现端到端自动化验证
- ✅ **OpenSpec文档** - 完整更新proposal.md、design.md、tasks.md
- ✅ **变更追踪** - 建立完整的OpenSpec变更记录机制

### 验证结果
- **配置验证**：✅ 通过 - 所有寄存器约束检查正常
- **随机化测试**：✅ 通过 - 100次随机化均满足约束条件
- **C2C比对**：✅ 通过 - Python与HLS输出零误差匹配
- **编译流程**：✅ 通过 - HLS代码改动自动检测并重新编译
- **端到端测试**：✅ 通过 - 完整流程自动化验证成功

### 技术亮点
1. **嵌套JSON结构**：寄存器元数据完整描述
2. **智能约束检查**：crop参数边界自动验证
3. **跨平台一致性**：Python与HLS配置完全同步
4. **编译流程集成**：代码变更自动触发重新编译
5. **可扩展架构**：为后续ISP模块提供标准化模板