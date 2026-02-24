#!/bin/bash
# HLS编译流程脚本
# 用于编译HLS模型，确保代码改动后重新编译

set -e

echo "🔧 HLS编译流程"
echo "==============="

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

# 检查依赖
check_dependencies() {
    echo "🔍 检查编译依赖..."
    
    # 检查g++
    if command -v g++ &> /dev/null; then
        success_msg "g++编译器已安装"
    else
        error_msg "未找到g++编译器"
        return 1
    fi
    
    # 检查nlohmann/json
    if [ -f "/usr/include/nlohmann/json.hpp" ] || [ -f "/usr/local/include/nlohmann/json.hpp" ]; then
        success_msg "nlohmann/json库已安装"
    else
        warning_msg "nlohmann/json库未找到，尝试安装..."
        if command -v apt-get &> /dev/null; then
            sudo apt-get update && sudo apt-get install -y nlohmann-json3-dev
        else
            error_msg "无法自动安装nlohmann/json，请手动安装"
            return 1
        fi
    fi
    
    return 0
}

# 清理旧的编译文件
clean_build() {
    echo "🧹 清理旧的编译文件..."
    
    # 清理可能的编译输出
    find . -name "*.o" -delete 2>/dev/null || true
    find . -name "*.out" -delete 2>/dev/null || true
    find . -name "tb_crop_enhanced" -delete 2>/dev/null || true
    
    success_msg "清理完成"
}

# 编译HLS测试平台
compile_hls_testbench() {
    echo "🔨 编译HLS测试平台..."
    
    # 编译tb_crop_enhanced
    if g++ -std=c++11 -I/usr/include -I/usr/local/include \
        src/hls/tb/tb_crop_enhanced.cpp \
        src/hls/utils/json_crop_config.cpp \
        src/hls/utils/pgm_ascii.cpp \
        -o tb_crop_enhanced \
        -pthread; then
        success_msg "tb_crop_enhanced编译成功"
    else
        error_msg "tb_crop_enhanced编译失败"
        return 1
    fi
    
    # 编译其他测试平台
    if [ -f "src/hls/tb/tb_crop_standalone.cpp" ]; then
        if g++ -std=c++11 -I/usr/include -I/usr/local/include \
            src/hls/tb/tb_crop_standalone.cpp \
            src/hls/utils/pgm_ascii.cpp \
            -o tb_crop_standalone \
            -pthread; then
            success_msg "tb_crop_standalone编译成功"
        else
            warning_msg "tb_crop_standalone编译失败（可选组件）"
        fi
    fi
    
    return 0
}

# 编译HLS核心模块
compile_hls_core() {
    echo "🏗️  编译HLS核心模块..."
    
    # 注意：这里只是语法检查，真正的HLS综合需要Vitis HLS工具
    # 我们使用g++进行语法验证
    
    if g++ -std=c++11 -I/usr/include -I/usr/local/include \
        -c src/hls/isp_crop.cpp \
        -o isp_crop_syntax_check.o \
        -DHLS_SYNTAX_CHECK; then
        success_msg "isp_crop.cpp语法检查通过"
        rm -f isp_crop_syntax_check.o
    else
        error_msg "isp_crop.cpp语法检查失败"
        return 1
    fi
    
    # 检查头文件
    if g++ -std=c++11 -I/usr/include -I/usr/local/include \
        -fsyntax-only src/hls/isp_crop.hpp; then
        success_msg "isp_crop.hpp语法检查通过"
    else
        error_msg "isp_crop.hpp语法检查失败"
        return 1
    fi
    
    return 0
}

# 验证编译结果
validate_build() {
    echo "✅ 验证编译结果..."
    
    # 检查可执行文件
    if [ -f "tb_crop_enhanced" ] && [ -x "tb_crop_enhanced" ]; then
        success_msg "tb_crop_enhanced可执行文件已生成"
    else
        error_msg "tb_crop_enhanced可执行文件未找到"
        return 1
    fi
    
    # 测试运行（使用--help或简单参数测试）
    if ./tb_crop_enhanced 2>&1 | grep -q "Usage:"; then
        success_msg "tb_crop_enhanced运行测试通过"
    else
        warning_msg "tb_crop_enhanced运行测试失败（可能需要输入参数）"
    fi
    
    return 0
}

# 生成编译报告
generate_build_report() {
    echo "📊 生成编译报告..."
    
    local report_file="/tmp/hls_build_report_$(date +%Y%m%d_%H%M%S).txt"
    
    {
        echo "HLS编译流程报告"
        echo "================"
        echo "生成时间: $(date)"
        echo ""
        echo "编译环境:"
        echo "---------"
        echo "g++版本: $(g++ --version | head -1)"
        echo "编译时间: $(date)"
        echo ""
        echo "编译结果:"
        echo "---------"
        
        if [ -f "tb_crop_enhanced" ]; then
            echo "✅ tb_crop_enhanced: 编译成功"
            echo "   文件大小: $(ls -lh tb_crop_enhanced | awk '{print $5}')"
            echo "   修改时间: $(stat -c %y tb_crop_enhanced)"
        else
            echo "❌ tb_crop_enhanced: 编译失败"
        fi
        
        if [ -f "tb_crop_standalone" ]; then
            echo "✅ tb_crop_standalone: 编译成功"
        else
            echo "⚠️  tb_crop_standalone: 未编译（可选）"
        fi
        
        echo ""
        echo "文件状态:"
        echo "---------"
        echo "核心源文件:"
        ls -la src/hls/isp_crop.* 2>/dev/null || echo "   核心文件未找到"
        echo ""
        echo "测试平台文件:"
        ls -la src/hls/tb/tb_crop_*.cpp 2>/dev/null || echo "   测试平台文件未找到"
        echo ""
        echo "工具文件:"
        ls -la src/hls/utils/*.cpp 2>/dev/null || echo "   工具文件未找到"
        
        echo ""
        echo "建议操作:"
        echo "---------"
        echo "1. 运行端到端测试验证功能"
        echo "2. 检查编译后的可执行文件"
        echo "3. 验证与Python模型的一致性"
        echo "4. 如有错误，检查依赖库安装"
        
    } > "$report_file"
    
    success_msg "编译报告已生成: $report_file"
    cat "$report_file"
}

# 显示使用帮助
show_help() {
    echo "HLS编译流程脚本"
    echo "==============="
    echo ""
    echo "使用方法: $0 [选项]"
    echo ""
    echo "选项:"
    echo "  -h, --help     显示此帮助信息"
    echo "  -c, --clean    清理编译文件"
    echo "  -r, --report   生成编译报告"
    echo "  -q, --quick    快速编译（跳过可选步骤）"
    echo ""
    echo "示例:"
    echo "  $0              # 完整编译流程"
    echo "  $0 --clean      # 清理编译文件"
    echo "  $0 --report     # 生成编译报告"
    echo "  $0 --quick      # 快速编译"
}

# 主函数
main() {
    local clean_only=false
    local report_only=false
    local quick_mode=false
    
    # 解析参数
    while [[ $# -gt 0 ]]; do
        case $1 in
            -h|--help)
                show_help
                exit 0
                ;;
            -c|--clean)
                clean_only=true
                shift
                ;;
            -r|--report)
                report_only=true
                shift
                ;;
            -q|--quick)
                quick_mode=true
                shift
                ;;
            *)
                error_msg "未知选项: $1"
                show_help
                exit 1
                ;;
        esac
    done
    
    if [ "$clean_only" = true ]; then
        clean_build
        exit 0
    fi
    
    if [ "$report_only" = true ]; then
        generate_build_report
        exit 0
    fi
    
    echo "🚀 开始HLS编译流程"
    echo "==================="
    
    # 检查依赖
    if ! check_dependencies; then
        exit 1
    fi
    
    # 清理旧文件
    clean_build
    
    # 编译核心模块
    if ! compile_hls_core; then
        exit 1
    fi
    
    # 编译测试平台
    if ! compile_hls_testbench; then
        exit 1
    fi
    
    # 验证结果
    if ! validate_build; then
        exit 1
    fi
    
    # 生成报告
    generate_build_report
    
    echo ""
    success_msg "🎉 HLS编译流程完成！"
    echo ""
    echo "💡 下一步建议:"
    echo "   1. 运行端到端测试: python3 python/tools/run_enhanced_test.py"
    echo "   2. 验证编译结果: ./tb_crop_enhanced --help"
    echo "   3. 检查OpenSpec变更记录"
    
    exit 0
}

# 如果直接运行脚本
if [ "${BASH_SOURCE[0]}" == "${0}" ]; then
    main "$@"
fi