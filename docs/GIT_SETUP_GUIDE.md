## Git仓库配置指南

### 远程仓库信息
- **远程仓库URL**: `git@github.com:zcxcz/openspec_dvlp.git`
- **访问方式**: SSH密钥认证
- **主要分支**: `master` (或 `main`)

### 快速配置步骤

```bash
# 1. 运行自动配置脚本
./scripts/setup_git_repo.sh

# 2. 或者手动配置
git init
git remote add origin git@github.com:zcxcz/openspec_dvlp.git
git config user.name "Your Name"
git config user.email "your.email@example.com"

# 3. 添加.gitignore规则
cp scripts/gitignore_template .gitignore

# 4. 初始提交
git add .
git commit -m "Initial commit with HLS ISP Crop Module"
git push -u origin master
```

### SSH密钥配置

如果推送失败，请确保已配置GitHub SSH密钥：

```bash
# 生成SSH密钥（如果还没有）
ssh-keygen -t ed25519 -C "your.email@example.com"

# 添加SSH密钥到ssh-agent
ssh-add ~/.ssh/id_ed25519

# 复制公钥到GitHub
cat ~/.ssh/id_ed25519.pub
# 然后添加到GitHub账户的SSH密钥设置中
```

### 常用Git操作

```bash
# 查看状态
git status

# 添加文件
git add <file>
git add .  # 添加所有变更

# 提交更改
git commit -m "描述性提交信息"

# 推送到远程
git push origin master

# 拉取更新
git pull origin master

# 查看提交历史
git log --oneline

# 查看远程分支
git branch -r
```

### 分支管理建议

```bash
# 创建功能分支
git checkout -b feature/new-feature

# 切换分支
git checkout master

# 合并分支
git merge feature/new-feature

# 删除分支
git branch -d feature/new-feature
```

### 提交规范

遵循以下提交信息格式：

```
类型: 简短描述

详细说明（可选）

- 功能点1
- 功能点2
```

**类型包括**：
- `feat`: 新功能
- `fix`: 修复bug
- `docs`: 文档更新
- `style`: 代码格式调整
- `refactor`: 代码重构
- `test`: 测试相关
- `chore`: 构建过程或辅助工具的变动

### 忽略文件配置

项目已配置.gitignore，排除以下文件：
- Python缓存文件（`__pycache__/`, `*.pyc`）
- C/C++编译输出（`*.o`, `*.exe`, `tb_crop_enhanced`）
- HLS编译临时文件（`*.log`, `*.jou`, `solution/`）
- 测试输出文件（`data/out/*.pgm`）
- IDE配置文件（`.vscode/`, `.idea/`）

### 备份和同步

定期推送更改到远程仓库：

```bash
# 查看未推送的提交
git log origin/master..master

# 强制推送（谨慎使用）
git push -f origin master

# 标签管理
git tag v1.0.0
git push origin v1.0.0
```

### 故障排除

**推送失败**：
- 检查SSH密钥配置
- 验证远程仓库权限
- 确认网络连接

**合并冲突**：
- 手动解决冲突文件
- 使用 `git mergetool` 辅助
- 测试解决后的代码

**历史重写**：
- 使用 `git rebase -i` 整理提交历史
- 谨慎操作，避免影响协作

### 与OpenSpec集成

Git提交会自动触发OpenSpec变更追踪：
- 每次提交都会记录到change_tracking.json
- 重大变更需要更新相关文档
- 遵循OpenSpec变更管理流程