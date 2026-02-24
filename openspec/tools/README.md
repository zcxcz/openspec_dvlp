# OpenSpec工具说明

## 📁 目录结构

```
openspec/tools/
├── core/                    # 核心工具
│   ├── change_tracker.py           # 变更检测核心
│   └── file_change_recorder.py     # 文件变更记录
├── automation/              # 自动化工具
│   ├── conversation_reminder.py    # 对话启动提醒
│   └── conversation_starter.py     # 对话启动检查
└── scripts/                 # 脚本工具
    ├── check_changes.sh           # 手动变更检查
    ├── automated_check.sh         # 自动化检查
    └── setup_openspec.sh          # 系统初始化
```

## 🛠️ 工具分类

### 核心工具（Core）
负责OpenSpec变更追踪的核心功能：

- **change_tracker.py** - 检测文件变更，生成变更报告
- **file_change_recorder.py** - 为文件添加标准化变更记录

### 自动化工具（Automation）
提供自动化检查和提醒功能：

- **conversation_reminder.py** - 在对话开始时自动检查变更状态
- **conversation_starter.py** - 对话启动时的完整系统检查

### 脚本工具（Scripts）
提供命令行接口的便捷脚本：

- **check_changes.sh** - 快速手动检查变更状态
- **automated_check.sh** - 完整的自动化验证流程
- **setup_openspec.sh** - 系统初始化和环境检查

## 🚀 使用指南

### 快速开始
```bash
# 对话开始时（自动执行）
python3 openspec/tools/automation/conversation_reminder.py

# 手动检查变更
bash openspec/tools/scripts/check_changes.sh

# 完整自动化检查
bash openspec/tools/scripts/automated_check.sh

# 系统初始化（首次使用）
bash openspec/tools/scripts/setup_openspec.sh
```

### 高级用法
```bash
# 检测具体文件变更
python3 openspec/tools/core/change_tracker.py

# 为文件添加变更记录
python3 openspec/tools/core/file_change_recorder.py

# 快速检查（仅检测变更）
bash openspec/tools/scripts/check_changes.sh --quick

# 生成详细报告
bash openspec/tools/scripts/automated_check.sh --report
```

## 📋 开发规范

### 新增工具规范
1. **分类明确** - 根据功能放入对应目录
2. **命名清晰** - 使用描述性的文件名
3. **文档完整** - 提供使用说明和参数说明
4. **测试充分** - 确保工具稳定可靠

### 工具间依赖
- 核心工具不依赖其他工具，保持独立性
- 自动化工具可以依赖核心工具
- 脚本工具可以组合多个工具功能

### 错误处理
- 所有工具必须提供清晰的错误信息
- 支持优雅的错误恢复
- 提供详细的调试信息选项

## 🔧 维护指南

### 定期维护
- 检查工具功能完整性
- 更新依赖关系
- 优化性能和用户体验

### 版本管理
- 记录工具版本和变更历史
- 保持向后兼容性
- 提供迁移指南

### 用户支持
- 提供详细的使用文档
- 建立问题反馈机制
- 定期收集用户建议

## 💡 最佳实践

1. **优先使用脚本工具** - 提供最佳的用户体验
2. **定期检查系统状态** - 确保变更追踪正常运行
3. **及时记录变更** - 避免遗漏重要的变更信息
4. **保持文档同步** - 代码和文档保持一致
5. **主动验证完整性** - 定期运行自动化检查