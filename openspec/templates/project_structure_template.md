# 项目结构模板

## 📁 标准项目结构

```
project-name/
├── README.md                 # 项目总览
├── LICENSE                   # 许可证文件
├── .gitignore               # Git忽略规则
├── requirements.txt         # Python依赖
├── setup.py                # 项目安装配置
├── pyproject.toml          # 现代Python项目配置
│
├── src/                    # 源代码目录
│   ├── __init__.py
│   ├── main.py             # 主程序入口
│   ├── core/               # 核心模块
│   │   ├── __init__.py
│   │   ├── module1.py
│   │   └── module2.py
│   ├── utils/              # 工具模块
│   │   ├── __init__.py
│   │   ├── helpers.py
│   │   └── validators.py
│   └── config/             # 配置模块
│       ├── __init__.py
│       ├── settings.py
│       └── constants.py
│
├── tests/                  # 测试代码
│   ├── __init__.py
│   ├── test_core.py
│   ├── test_utils.py
│   └── fixtures/           # 测试数据
│       ├── __init__.py
│       └── sample_data.json
│
├── docs/                   # 文档目录
│   ├── README.md
│   ├── api.md             # API文档
│   ├── user_guide.md      # 用户指南
│   └── development.md     # 开发文档
│
├── scripts/               # 脚本工具
│   ├── setup.sh          # 环境设置
│   ├── run_tests.sh      # 运行测试
│   └── deploy.sh         # 部署脚本
│
├── config/                # 配置文件
│   ├── config.json       # 主配置文件
│   ├── development.json  # 开发环境配置
│   ├── production.json   # 生产环境配置
│   └── test.json         # 测试环境配置
│
├── data/                  # 数据文件
│   ├── raw/              # 原始数据
│   ├── processed/        # 处理后的数据
│   └── metadata.json     # 数据元信息
│
├── logs/                  # 日志文件
│   ├── app.log          # 应用日志
│   └── error.log        # 错误日志
│
├── output/               # 输出目录
│   ├── results/          # 结果文件
│   └── reports/          # 报告文件
│
└── openspec/             # OpenSpec变更追踪
    ├── changes/
    │   └── {project-name}/
    │       ├── proposal.md
    │       ├── design.md
    │       ├── tasks.md
    │       └── change_records/
    └── tools/
        ├── core/
        ├── automation/
        └── scripts/
```

## 🎯 目录说明

### 核心目录

#### `src/` - 源代码
- **main.py** - 应用程序主入口点
- **core/** - 核心业务逻辑模块
- **utils/** - 通用工具函数和类
- **config/** - 配置管理和常量定义

#### `tests/` - 测试代码
- **单元测试** - 每个模块对应的测试文件
- **集成测试** - 多模块协作测试
- **fixtures/** - 测试数据和模拟对象

#### `docs/` - 项目文档
- **README.md** - 项目快速开始指南
- **api.md** - API接口文档
- **user_guide.md** - 详细用户手册
- **development.md** - 开发指南和贡献规范

#### `config/` - 配置文件
- **config.json** - 主配置文件
- **环境配置** - 不同环境的特定配置
- **配置验证** - 配置文件格式验证

#### `data/` - 数据管理
- **raw/** - 原始输入数据
- **processed/** - 处理后的数据
- **metadata.json** - 数据描述和元信息

#### `scripts/` - 自动化脚本
- **setup.sh** - 开发环境初始化
- **run_tests.sh** - 测试执行脚本
- **deploy.sh** - 部署和发布脚本

### OpenSpec集成

#### `openspec/` - 变更追踪
- **changes/** - 项目变更记录
- **tools/** - 变更追踪工具
- **templates/** - 标准化模板

## 📋 文件命名规范

### Python文件
- 使用小写字母和下划线
- 描述性命名，避免过于通用
- 模块文件：`module_name.py`
- 测试文件：`test_module_name.py`

### 配置文件
- JSON格式：使用`.json`扩展名
- YAML格式：使用`.yaml`或`.yml`扩展名
- 环境特定：添加环境后缀

### 文档文件
- 使用小写字母和连字符
- README文件：使用大写`README.md`
- 指南文档：`user-guide.md`
- API文档：`api-reference.md`

## 🔧 配置模板

### pyproject.toml
```toml
[build-system]
requires = ["setuptools>=45", "wheel"]
build-backend = "setuptools.build_meta"

[project]
name = "project-name"
version = "0.1.0"
description = "项目描述"
authors = [{name = "作者名", email = "邮箱"}]
license = {text = "MIT"}
readme = "README.md"
requires-python = ">=3.8"
dependencies = [
    "numpy>=1.20.0",
    "pandas>=1.3.0",
]

[project.optional-dependencies]
dev = [
    "pytest>=6.0",
    "black",
    "flake8",
]

[tool.pytest.ini_options]
testpaths = ["tests"]
python_files = ["test_*.py"]
```

### .gitignore
```gitignore
# Python
__pycache__/
*.py[cod]
*$py.class
*.so
.Python
env/
venv/

# IDE
.vscode/
.idea/
*.swp
*.swo

# 数据文件
*.log
*.tmp
.DS_Store

# 构建输出
build/
dist/
*.egg-info/

# 测试输出
.pytest_cache/
.coverage
htmlcov/
```

### requirements.txt
```
# 核心依赖
numpy>=1.20.0
pandas>=1.3.0

# 可选依赖
matplotlib>=3.3.0
seaborn>=0.11.0

# 开发依赖（单独文件）
# -r requirements-dev.txt
```

## 🚀 项目初始化

### 1. 创建项目结构
```bash
# 使用模板创建项目
mkdir project-name
cd project-name

# 创建目录结构
mkdir -p src/{core,utils,config}
mkdir -p tests/fixtures
mkdir -p docs
mkdir -p scripts
mkdir -p config
mkdir -p data/{raw,processed}
mkdir -p logs
mkdir -p output/{results,reports}
mkdir -p openspec/changes/project-name/change_records
```

### 2. 初始化文件
```bash
# 创建初始化文件
touch src/__init__.py
touch src/core/__init__.py
touch src/utils/__init__.py
touch src/config/__init__.py
touch tests/__init__.py
touch tests/fixtures/__init__.py
```

### 3. 配置版本控制
```bash
# 初始化Git仓库
git init

# 添加初始文件
git add .
git commit -m "Initial project structure"

# 添加远程仓库（可选）
# git remote add origin https://github.com/username/project-name.git
# git push -u origin main
```

### 4. 设置开发环境
```bash
# 创建虚拟环境
python -m venv venv
source venv/bin/activate  # Linux/Mac
# venv\Scripts\activate  # Windows

# 安装依赖
pip install -r requirements.txt
pip install -r requirements-dev.txt

# 安装项目包
pip install -e .
```

## 📊 项目状态监控

### 健康检查
- **目录完整性** - 所有必需目录是否存在
- **文件一致性** - 配置文件格式和内容验证
- **依赖可用性** - 所有依赖是否正确安装
- **测试覆盖率** - 代码测试覆盖情况

### 性能监控
- **构建时间** - 项目构建和测试执行时间
- **内存使用** - 运行时的内存消耗
- **磁盘空间** - 项目占用的存储空间
- **依赖更新** - 第三方依赖的安全更新

## 🔍 最佳实践

### 目录组织
1. **逻辑分组** - 按功能模块组织代码
2. **层次清晰** - 避免过深的目录嵌套
3. **命名一致** - 使用统一的命名约定
4. **文档完整** - 每个目录都有README说明

### 文件管理
1. **版本控制** - 所有源代码纳入版本控制
2. **忽略规则** - 正确配置.gitignore
3. **备份策略** - 重要数据定期备份
4. **清理机制** - 定期清理临时和输出文件

### 协作规范
1. **分支策略** - 使用Git Flow或类似策略
2. **代码审查** - 所有变更经过代码审查
3. **文档同步** - 代码和文档同步更新
4. **变更记录** - 使用OpenSpec记录所有变更