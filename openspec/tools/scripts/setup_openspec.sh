#!/bin/bash
# OpenSpec系统初始化脚本
# 用于设置和验证OpenSpec变更追踪系统

set -e

echo "🔧 OpenSpec系统初始化"
echo "======================="

# 颜色定义
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# 函数：显示信息
info_msg() {
    echo -e "${BLUE}ℹ️  $1${NC}"
}

# 函数：显示成功信息
success_msg() {
    echo -e "${GREEN}✅ $1${NC}"
}

# 函数：显示警告信息
warning_msg() {
    echo -e "${YELLOW}⚠️  $1${NC}"
}

# 函数：显示错误信息
error_msg() {
    echo -e "${RED}❌ 错误: $1${NC}"
}

# 检查目录结构
check_directory_structure() {
    echo "📁 检查目录结构..."
    
    local required_dirs=(
        "openspec"
        "openspec/tools"
        "openspec/tools/scripts"
        "openspec/tools/core"
        "openspec/tools/automation"
        "openspec/templates"
        "openspec/changes"
    )
    
    for dir in "${required_dirs[@]}"; do
        if [ -d "$dir" ]; then
            success_msg "目录存在: $dir"
        else
            info_msg "创建目录: $dir"
            mkdir -p "$dir"
        fi
    done
}

# 检查必需文件
check_required_files() {
    echo "📄 检查必需文件..."
    
    local required_files=(
        "openspec/CHANGE_TRACKING.md"
        "openspec/tools/change_tracker.py"
        "openspec/tools/file_change_recorder.py"
        "openspec/tools/scripts/check_changes.sh"
        "openspec/tools/scripts/automated_check.sh"
    )
    
    local missing_files=()
    
    for file in "${required_files[@]}"; do
        if [ -f "$file" ]; then
            success_msg "文件存在: $file"
        else
            warning_msg "缺失文件: $file"
            missing_files+=("$file")
        fi
    done
    
    if [ ${#missing_files[@]} -gt 0 ]; then
        error_msg "发现缺失文件，系统可能未正确安装"
        return 1
    fi
    
    return 0
}

# 验证Python环境
check_python_environment() {
    echo "🐍 验证Python环境..."
    
    if command -v python3 &> /dev/null; then
        success_msg "Python3已安装"
        
        # 测试核心工具
        if python3 openspec/tools/change_tracker.py --help &> /dev/null; then
            success_msg "核心工具可正常运行"
        else
            warning_msg "核心工具测试失败，可能需要安装依赖"
        fi
    else
        error_msg "未找到Python3，请先安装Python3"
        return 1
    fi
}

# 设置权限
set_permissions() {
    echo "🔒 设置文件权限..."
    
    # 设置脚本可执行
    chmod +x openspec/tools/scripts/*.sh 2>/dev/null || true
    
    success_msg "权限设置完成"
}

# 创建配置文件
create_config() {
    echo "⚙️  创建配置文件..."
    
    cat > openspec/config.json << EOF
{
  "version": "1.0",
  "created_at": "$(date -Iseconds)",
  "settings": {
    "auto_check": true,
    "verbose_logging": false,
    "backup_changes": true,
    "max_file_size_mb": 10
  },
  "monitored_patterns": [
    "data/*.json",
    "python/tools/*.py",
    "src/hls/tb/*.cpp",
    "src/hls/*.cpp",
    "src/hls/*.h",
    "openspec/changes/*/*.md"
  ],
  "excluded_patterns": [
    "*.log",
    "*.tmp",
    "*/__pycache__/*",
    "*/build/*"
  ]
}
EOF
    
    success_msg "配置文件已创建"
}

# 运行系统测试
run_system_test() {
    echo "🧪 运行系统测试..."
    
    # 测试变更检测
    if python3 openspec/tools/change_tracker.py > /dev/null 2>&1; then
        success_msg "变更检测测试通过"
    else
        error_msg "变更检测测试失败"
        return 1
    fi
    
    # 测试自动化检查
    if bash openspec/tools/scripts/check_changes.sh --quick > /dev/null 2>&1; then
        success_msg "自动化检查测试通过"
    else
        warning_msg "自动化检查测试失败（可能有未记录变更）"
    fi
    
    return 0
}

# 显示使用指南
show_usage_guide() {
    echo ""
    echo "📖 使用指南"
    echo "==========="
    echo ""
    echo "快速开始:"
    echo "  python3 openspec/tools/conversation_reminder.py  # 对话启动提醒"
    echo "  bash openspec/tools/scripts/check_changes.sh      # 手动检查"
    echo "  bash openspec/tools/scripts/automated_check.sh    # 完整检查"
    echo ""
    echo "常用命令:"
    echo "  python3 openspec/tools/change_tracker.py          # 检测变更"
    echo "  python3 openspec/tools/file_change_recorder.py     # 记录变更"
    echo ""
    echo "查看文档:"
    echo "  cat openspec/CHANGE_TRACKING.md                   # 变更追踪指南"
    echo "  cat openspec/CHANGE_TRACKING_COMPLETE.md          # 完整系统指南"
    echo ""
}

# 主函数
main() {
    echo "🚀 OpenSpec系统初始化"
    echo "====================="
    echo ""
    
    # 执行初始化步骤
    check_directory_structure
    
    if ! check_required_files; then
        error_msg "系统文件不完整，请先确保所有文件已正确安装"
        exit 1
    fi
    
    if ! check_python_environment; then
        error_msg "Python环境检查失败"
        exit 1
    fi
    
    set_permissions
    create_config
    
    if ! run_system_test; then
        warning_msg "系统测试发现一些问题，但基本功能可用"
    fi
    
    echo ""
    success_msg "🎉 OpenSpec系统初始化完成！"
    echo ""
    
    show_usage_guide
    
    echo "💡 提示: 系统已就绪，可以开始使用变更追踪功能"
    echo "🔍 建议: 定期运行检查工具，确保所有变更都被正确记录"
}

# 如果直接运行脚本
if [ "${BASH_SOURCE[0]}" == "${0}" ]; then
    main "$@"
fi