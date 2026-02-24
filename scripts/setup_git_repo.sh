#!/bin/bash
# Git配置和远程仓库设置脚本

echo "🚀 Git仓库配置脚本"
echo "==================="

# 颜色定义
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

success_msg() {
    echo -e "${GREEN}✅ $1${NC}"
}

warning_msg() {
    echo -e "${YELLOW}⚠️  $1${NC}"
}

error_msg() {
    echo -e "${RED}❌ 错误: $1${NC}"
}

info_msg() {
    echo -e "${BLUE}ℹ️  $1${NC}"
}

# 检查git是否已初始化
check_git_init() {
    if [ -d ".git" ]; then
        success_msg "Git仓库已初始化"
        return 0
    else
        warning_msg "Git仓库未初始化，正在初始化..."
        git init
        return $?
    fi
}

# 配置用户信息
configure_git_user() {
    echo "配置Git用户信息..."
    
    # 检查是否已有配置
    user_name=$(git config user.name)
    user_email=$(git config user.email)
    
    if [ -z "$user_name" ]; then
        info_msg "请输入Git用户名:"
        read -r name
        git config user.name "$name"
    else
        success_msg "Git用户名已配置: $user_name"
    fi
    
    if [ -z "$user_email" ]; then
        info_msg "请输入Git邮箱:"
        read -r email
        git config user.email "$email"
    else
        success_msg "Git邮箱已配置: $user_email"
    fi
}

# 添加远程仓库
add_remote_repo() {
    echo "配置远程仓库..."
    
    remote_url="git@github.com:zcxcz/openspec_dvlp.git"
    
    # 检查是否已有远程仓库
    if git remote get-url origin &>/dev/null; then
        current_url=$(git remote get-url origin)
        if [ "$current_url" = "$remote_url" ]; then
            success_msg "远程仓库已配置: $remote_url"
        else
            warning_msg "远程仓库URL不匹配，当前: $current_url"
            info_msg "是否更新为: $remote_url ? (y/n)"
            read -r response
            if [ "$response" = "y" ] || [ "$response" = "Y" ]; then
                git remote set-url origin "$remote_url"
                success_msg "远程仓库已更新"
            fi
        fi
    else
        git remote add origin "$remote_url"
        success_msg "远程仓库已添加: $remote_url"
    fi
}

# 创建.gitignore文件
create_gitignore() {
    echo "创建.gitignore文件..."
    
    cat > .gitignore << 'EOF'
# Python
__pycache__/
*.py[cod]
*$py.class
*.so
.Python
build/
develop-eggs/
dist/
downloads/
eggs/
.eggs/
lib/
lib64/
parts/
sdist/
var/
wheels/
*.egg-info/
.installed.cfg
*.egg
MANIFEST

# C/C++
*.o
*.obj
*.exe
*.out
*.app
*.i
*.s
*.ko
*.elf
*.dSYM/

# HLS编译输出
*.log
*.jou
*.str
*.dat
*.dir
*.wdb
*.wcfg
*.pb
solution/
solution1/
project/
implement/

# 测试输出
data/out/*.pgm
data/out/*.txt
*.tmp
*.temp
/tmp/

# IDE
.vscode/
.idea/
*.swp
*.swo
*~

# OS
.DS_Store
Thumbs.db

# 临时文件
*.bak
*.backup
*.old

# 编译输出
tb_crop_enhanced
tb_crop_standalone
*.o
EOF
    
    success_msg ".gitignore文件已创建"
}

# 创建初始提交
create_initial_commit() {
    echo "创建初始提交..."
    
    # 添加所有文件
    git add .
    
    # 检查是否有文件需要提交
    if git diff --staged --quiet; then
        warning_msg "没有文件需要提交"
    else
        git commit -m "Initial commit: HLS ISP Crop Module with OpenSpec

- Enhanced JSON configuration with register metadata
- Python/HLS C2C validation framework
- Automated compilation and testing pipeline
- OpenSpec documentation structure
- Register validation and randomization tools"
        
        success_msg "初始提交已创建"
    fi
}

# 推送到远程仓库
push_to_remote() {
    echo "推送到远程仓库..."
    
    # 检查是否可以推送
    if git ls-remote origin &>/dev/null; then
        info_msg "正在推送到远程仓库..."
        
        # 设置上游分支
        git push -u origin master 2>/dev/null || git push -u origin main 2>/dev/null || {
            warning_msg "推送失败，可能需要配置SSH密钥或权限"
            info_msg "请确保:"
            info_msg "1. 已配置GitHub SSH密钥"
            info_msg "2. 有权限访问仓库: git@github.com:zcxcz/openspec_dvlp.git"
            info_msg "3. 网络连接正常"
        }
    else
        warning_msg "无法连接到远程仓库"
        info_msg "请检查网络连接和SSH密钥配置"
    fi
}

# 显示配置信息
show_config_info() {
    echo ""
    echo "📋 Git配置信息:"
    echo "==============="
    
    echo "Git版本: $(git --version)"
    echo "当前分支: $(git branch --show-current 2>/dev/null || echo '未确定')"
    echo "远程仓库:"
    git remote -v
    echo ""
    echo "用户信息:"
    echo "用户名: $(git config user.name)"
    echo "邮箱: $(git config user.email)"
    echo ""
    echo "仓库状态:"
    git status --short
}

# 主函数
main() {
    echo "🚀 开始Git仓库配置"
    echo "=================="
    
    # 检查git是否安装
    if ! command -v git &>/dev/null; then
        error_msg "Git未安装，请先安装Git"
        exit 1
    fi
    
    # 初始化git仓库
    if ! check_git_init; then
        error_msg "Git仓库初始化失败"
        exit 1
    fi
    
    # 配置用户信息
    configure_git_user
    
    # 添加远程仓库
    add_remote_repo
    
    # 创建.gitignore
    create_gitignore
    
    # 创建初始提交
    create_initial_commit
    
    # 显示配置信息
    show_config_info
    
    echo ""
    success_msg "🎉 Git仓库配置完成！"
    echo ""
    echo "💡 后续操作:"
    echo "   1. 推送到远程: git push -u origin master"
    echo "   2. 查看状态: git status"
    echo "   3. 添加文件: git add <文件>"
    echo "   4. 提交更改: git commit -m '描述'"
    echo "   5. 推送到远程: git push"
    echo ""
    echo "🔗 远程仓库: git@github.com:zcxcz/openspec_dvlp.git"
}

# 如果直接运行脚本
if [ "${BASH_SOURCE[0]}" == "${0}" ]; then
    main "$@"
fi