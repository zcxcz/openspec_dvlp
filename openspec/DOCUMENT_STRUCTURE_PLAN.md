# OpenSpec文档结构统一规划

## 📁 目标目录结构

```
openspec/
├── README.md                    # OpenSpec系统总览
├── CHANGE_TRACKING.md          # 变更追踪机制总览
├── CHANGE_TRACKING_COMPLETE.md # 完整系统指南
├── changes/                     # 具体变更项目
│   └── hls-isp-demo-c2c/
│       ├── README.md           # 项目说明
│       ├── proposal.md         # 项目提案
│       ├── design.md           # 设计方案
│       ├── tasks.md            # 任务清单
│       └── specs/              # 详细规格文档
├── tools/                      # 工具脚本
│   ├── README.md              # 工具说明
│   ├── core/
│   │   ├── change_tracker.py           # 核心变更检测
│   │   ├── file_change_recorder.py     # 文件变更记录
│   │   └── openspec_manager.py        # 综合管理工具
│   ├── automation/
│   │   ├── conversation_reminder.py    # 对话启动提醒
│   │   ├── conversation_starter.py    # 对话启动检查
│   │   └── change_validator.py       # 变更验证器
│   └── scripts/
│       ├── check_changes.sh          # 手动检查脚本
│       ├── automated_check.sh        # 自动化检查
│       └── setup_openspec.sh         # 系统初始化
└── templates/
    ├── change_record_template.md     # 变更记录模板
    ├── file_header_template.py      # 文件头模板
    └── project_structure_template.md # 项目结构模板
```

## 🎯 文件分类原则

### 1. 文档类文件（放在openspec/）
- 系统级说明文档
- 变更追踪机制文档
- 跨项目的通用指南

### 2. 项目类文件（放在openspec/changes/{project}/）
- 具体项目的proposal/design/tasks
- 项目相关的规格文档
- 项目特定的变更记录

### 3. 工具类文件（放在openspec/tools/）
- Python工具脚本
- Shell自动化脚本
- 模板和配置文件

### 4. 模板类文件（放在openspec/templates/）
- 标准化的文档模板
- 代码文件头模板
- 项目结构模板

## 🔄 迁移计划

### 阶段1：工具脚本归位
- 将根目录的`.sh`文件移动到`openspec/tools/scripts/`
- 更新所有引用路径
- 保持向后兼容性

### 阶段2：建立模板系统
- 创建标准化的模板文件
- 建立模板使用流程
- 提供模板生成工具

### 阶段3：优化工具分类
- 按功能分类工具脚本
- 建立工具间的依赖关系
- 提供统一的工具接口

### 阶段4：完善文档体系
- 补充缺失的README文件
- 建立交叉引用体系
- 提供完整的使用指南

## 📋 实施检查清单

### 立即执行
- [ ] 创建标准化的目录结构
- [ ] 迁移现有的`.sh`脚本
- [ ] 更新路径引用
- [ ] 验证系统功能完整性

### 后续优化
- [ ] 建立模板系统
- [ ] 完善工具分类
- [ ] 补充文档说明
- [ ] 建立使用培训

## 🚨 重要原则

1. **统一性**：所有OpenSpec相关文件必须放在openspec目录下
2. **清晰性**：目录结构必须清晰易懂
3. **一致性**：文件命名和组织方式保持一致
4. **可维护性**：便于长期维护和扩展
5. **向后兼容**：确保现有功能不受影响