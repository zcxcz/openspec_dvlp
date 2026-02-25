#!/bin/bash
# OpenSpec自动化变更检查脚本
# 新版本位置：openspec/tools/scripts/
# 提供标准化的OpenSpec变更检查功能

set -e

echo "🔄 OpenSpec自动化变更追踪"
echo "================================"

# 颜色定义
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# 函数：显示错误信息
error_msg() {
    echo -e "${RED}❌ 错误: $1${NC}"
}

# 函数：显示成功信息
success_msg() {
    echo -e "${GREEN}✅ $1${NC}"
}

# 函数：显示警告信息
warning_msg() {
    echo -e "${YELLOW}⚠️  $1${NC}"
}

# 检查Python环境
check_python() {
    if command -v python3 &> /dev/null; then
        success_msg "Python3环境正常"
        return 0
    else
        error_msg "未找到Python3，请安装Python3"
        return 1
    fi
}

# 运行变更检测
run_change_detection() {
    echo "🔍 检测文件变更..."
    
    if python3 openspec/tools/change_tracker.py > /tmp/change_report.txt 2>&1; then
        success_msg "变更检测完成"
        cat /tmp/change_report.txt
        
        # 检查是否有未记录变更
        if grep -q "检测到文件变更" /tmp/change_report.txt; then
            warning_msg "发现未记录变更，请更新OpenSpec文档"
            return 1
        elif grep -q "所有变更已正确记录" /tmp/change_report.txt; then
            success_msg "所有变更已正确记录"
            return 0
        else
            warning_msg "变更状态不明确，请手动检查"
            return 1
        fi
    else
        error_msg "变更检测失败"
        return 1
    fi
}

# 验证OpenSpec文档完整性
check_openspec_integrity() {
    echo "📋 检查OpenSpec文档完整性..."
    
    local issues=0
    
    # 检查关键文档
    local docs=(
        "openspec/CHANGE_TRACKING.md"
        "openspec/changes/hls-isp-demo-c2c/proposal.md"
        "openspec/changes/hls-isp-demo-c2c/design.md"
        "openspec/changes/hls-isp-demo-c2c/tasks.md"
    )
    
    for doc in "${docs[@]}"; do
        if [ -f "$doc" ]; then
            success_msg "找到文档: $doc"
            
            # 检查是否包含变更记录
            if grep -q "变更记录\|近期变更\|Change" "$doc"; then
                success_msg "文档包含变更记录: $doc"
            else
                warning_msg "文档可能缺少变更记录: $doc"
                ((issues++))
            fi
        else
            error_msg "缺失文档: $doc"
            ((issues++))
        fi
    done
    
    return $issues
}

# 生成变更报告
generate_change_report() {
    echo "📊 生成变更报告..."
    
    local report_file="/tmp/openspec_change_report_$(date +%Y%m%d_%H%M%S).txt"
    
    {
        echo "OpenSpec变更追踪报告"
        echo "===================="
        echo "生成时间: $(date)"
        echo ""
        
        echo "文件状态统计:"
        echo "-------------"
        find openspec -name "*.md" -exec grep -l "变更记录\|近期变更" {} \; | wc -l | xargs echo "包含变更记录的文档数:"
        
        echo ""
        echo "最近修改的关键文件:"
        echo "------------------"
        find data python/tools src/hls -name "*.py" -o -name "*.cpp" -o -name "*.json" | head -10 | while read file; do
            if [ -f "$file" ]; then
                echo "$(stat -c %y "$file" 2>/dev/null || echo "时间未知") - $file"
            fi
        done | sort -r | head -5
        
        echo ""
        echo "建议操作:"
        echo "--------"
        echo "1. 检查是否有未记录的变更"
        echo "2. 更新相关OpenSpec文档"
        echo "3. 验证所有变更已通过测试"
        echo "4. 确保配置一致性"
        
    } > "$report_file"
    
    success_msg "变更报告已生成: $report_file"
    cat "$report_file"
}

# 显示使用帮助
show_help() {
    echo "OpenSpec变更检查工具"
    echo "===================="
    echo ""
    echo "使用方法: $0 [选项]"
    echo ""
    echo "选项:"
    echo "  -h, --help     显示此帮助信息"
    echo "  -q, --quick    快速检查（仅检测变更）"
    echo "  -f, --full     完整检查（包含文档验证）"
    echo "  -r, --report   生成详细报告"
    echo ""
    echo "示例:"
    echo "  $0              # 默认完整检查"
    echo "  $0 --quick      # 仅检测变更"
    echo "  $0 --report     # 生成详细报告"
}

# 主函数
main() {
    local quick_mode=false
    local report_only=false
    
    # 解析参数
    while [[ $# -gt 0 ]]; do
        case $1 in
            -h|--help)
                show_help
                exit 0
                ;;
            -q|--quick)
                quick_mode=true
                shift
                ;;
            -r|--report)
                report_only=true
                shift
                ;;
            -f|--full)
                quick_mode=false
                shift
                ;;
            *)
                error_msg "未知选项: $1"
                show_help
                exit 1
                ;;
        esac
    done
    
    echo "🚀 开始OpenSpec自动化检查"
    echo "========================"
    
    # 检查Python环境
    if ! check_python; then
        exit 1
    fi
    
    if [ "$report_only" = true ]; then
        generate_change_report
        exit 0
    fi
    
    # 运行变更检测
    local change_status=0
    if ! run_change_detection; then
        change_status=1
    fi
    
    # 快速模式跳过文档检查
    if [ "$quick_mode" = false ]; then
        # 检查文档完整性
        local doc_status=0
        if ! check_openspec_integrity; then
            doc_status=1
        fi
        
        # 生成报告
        generate_change_report
        
        echo ""
        echo "🎯 检查结果总结"
        echo "=================="
        
        if [ $change_status -eq 0 ] && [ $doc_status -eq 0 ]; then
            success_msg "✨ 所有检查通过！OpenSpec文档完整"
            exit 0
        else
            warning_msg "⚠️  发现一些问题需要处理："
            [ $change_status -ne 0 ] && echo "   - 有未记录的变更"
            [ $doc_status -ne 0 ] && echo "   - 文档完整性问题"
            echo ""
            echo "💡 建议："
            echo "   1. 运行 'python3 openspec/tools/file_change_recorder.py' 记录变更"
            echo "   2. 更新相关OpenSpec文档"
            echo "   3. 重新运行本脚本验证修复"
            exit 1
        fi
    else
        # 快速模式结果
        if [ $change_status -eq 0 ]; then
            success_msg "✅ 快速检查通过！未发现未记录变更"
            exit 0
        else
            warning_msg "⚠️  发现未记录变更，建议完整检查"
            exit 1
        fi
    fi
}

# 如果直接运行脚本
if [ "${BASH_SOURCE[0]}" == "${0}" ]; then
    main "$@"
fi