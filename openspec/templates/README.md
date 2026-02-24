# OpenSpec模板系统说明

## 📁 模板目录结构

```
openspec/templates/
├── change_record_template.md     # 变更记录模板
├── file_header_template.py      # 文件头模板生成器
└── project_structure_template.md # 项目结构模板
```

## 🎯 模板分类

### 1. 变更记录模板
用于标准化变更记录的格式和内容，确保所有变更都有完整、一致的记录。

**使用场景：**
- 新功能开发
- 错误修复
- 代码重构
- 文档更新
- 配置调整

**关键字段：**
- 基本信息（日期、类型、优先级）
- 详细变更描述
- 影响文件列表
- 测试验证结果
- 风险评估和回滚方案

### 2. 文件头模板
用于为Python文件生成标准化的文件头注释，包含项目信息和变更追踪。

**功能特点：**
- 自动生成文件头
- 支持OpenSpec特定信息
- 包含依赖和版本信息
- 提供项目路径配置

**使用方法：**
```python
from templates.file_header_template import generate_file_header

header = generate_file_header(
    filename="my_tool.py",
    description="我的工具描述",
    author="开发团队",
    version="1.0.0"
)
print(header)
```

### 3. 项目结构模板
提供标准化的项目目录结构，确保项目组织的一致性和可维护性。

**包含内容：**
- 推荐的目录结构
- 文件命名规范
- 配置文件模板
- 初始化脚本
- 最佳实践指南

## 🚀 使用指南

### 变更记录模板使用

1. **复制模板**
   ```bash
   cp openspec/templates/change_record_template.md openspec/changes/project-name/change_records/change_YYYYMMDD_description.md
   ```

2. **填写信息**
   根据实际情况填写模板中的所有字段，确保信息完整准确。

3. **标记状态**
   使用 `[x]` 标记完成的项目，使用 `[ ]` 标记待完成项目。

4. **关联文档**
   在相关的OpenSpec文档中引用此变更记录。

### 文件头模板使用

1. **标准文件头**
   ```python
   from templates.file_header_template import generate_file_header
   
   header = generate_file_header(
       filename="new_module.py",
       description="新模块的功能描述",
       dependencies=["json", "pathlib"]
   )
   ```

2. **OpenSpec文件头**
   ```python
   from templates.file_header_template import generate_openspec_file_header
   
   header = generate_openspec_file_header(
       filename="change_tracker.py",
       description="OpenSpec变更追踪工具",
       change_type="enhancement",
       related_changes=["project-name"]
   )
   ```

### 项目结构模板使用

1. **创建新项目**
   按照模板中的目录结构创建项目目录和文件。

2. **配置文件**
   使用提供的配置文件模板（pyproject.toml、requirements.txt等）。

3. **初始化项目**
   运行模板中提供的初始化脚本。

4. **版本控制**
   按照模板中的.gitignore规则设置版本控制。

## 📋 模板规范

### 命名规范
- **变更记录**: `change_YYYYMMDD_description.md`
- **文件头**: 遵循Python文件命名规范
- **项目结构**: 使用描述性的目录名

### 内容规范
- **完整性**: 所有必填字段都必须填写
- **准确性**: 信息必须真实准确
- **一致性**: 使用统一的术语和格式
- **可读性**: 内容清晰易懂

### 版本管理
- **模板版本**: 记录模板的版本信息
- **使用记录**: 跟踪模板的使用情况
- **更新历史**: 记录模板的变更历史

## 🔧 模板维护

### 定期更新
- 根据实际使用情况优化模板内容
- 添加新的模板类型
- 更新最佳实践和规范

### 用户反馈
- 收集用户对模板的意见和建议
- 根据反馈改进模板设计
- 提供模板使用培训

### 质量保证
- 验证模板的有效性
- 确保模板的一致性
- 提供模板使用指导

## 💡 最佳实践

### 模板使用
1. **选择合适的模板** - 根据具体需求选择最适合的模板
2. **完整填写信息** - 确保所有必要信息都已填写
3. **保持一致性** - 在整个项目中保持模板使用的一致性
4. **及时更新** - 根据实际情况及时更新模板内容

### 模板开发
1. **需求驱动** - 根据实际需求开发新模板
2. **用户友好** - 设计易于使用的模板界面
3. **灵活可扩展** - 确保模板具有良好的扩展性
4. **文档完整** - 为每个模板提供详细的使用说明

### 团队协作
1. **统一标准** - 团队使用统一的模板标准
2. **共享经验** - 分享模板使用的最佳实践
3. **持续改进** - 根据团队反馈持续优化模板
4. **培训支持** - 为新成员提供模板使用培训