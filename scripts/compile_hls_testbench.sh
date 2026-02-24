#!/bin/bash
# 简化的HLS测试平台编译脚本
# 专注于编译测试平台，跳过HLS核心模块的语法检查

set -e

echo "🔧 HLS测试平台编译流程"
echo "====================="

# 颜色定义
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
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

# 检查依赖
check_dependencies() {
    echo "🔍 检查编译依赖..."
    
    # 检查g++
    if command -v g++ &> /dev/null; then
        success_msg "g++编译器已安装: $(g++ --version | head -1)"
    else
        error_msg "未找到g++编译器"
        return 1
    fi
    
    # 检查nlohmann/json
    if [ -f "/usr/include/nlohmann/json.hpp" ] || [ -f "/usr/local/include/nlohmann/json.hpp" ]; then
        success_msg "nlohmann/json库已安装"
    else
        warning_msg "nlohmann/json库未找到"
        if command -v apt-get &> /dev/null; then
            echo "尝试安装: sudo apt-get install -y nlohmann-json3-dev"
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
    find . -name "tb_crop_standalone" -delete 2>/dev/null || true
    
    success_msg "清理完成"
}

# 编译HLS测试平台
compile_testbenches() {
    echo "🔨 编译HLS测试平台..."
    
    # 编译tb_crop_enhanced
    echo "编译 tb_crop_enhanced..."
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
    
    # 编译tb_crop_standalone（如果存在）
    if [ -f "src/hls/tb/tb_crop_standalone.cpp" ]; then
        echo "编译 tb_crop_standalone..."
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

# 验证编译结果
validate_build() {
    echo "✅ 验证编译结果..."
    
    # 检查可执行文件
    if [ -f "tb_crop_enhanced" ] && [ -x "tb_crop_enhanced" ]; then
        success_msg "tb_crop_enhanced可执行文件已生成"
        
        # 显示文件信息
        ls -lh tb_crop_enhanced
    else
        error_msg "tb_crop_enhanced可执行文件未找到"
        return 1
    fi
    
    # 测试运行（使用错误参数触发帮助信息）
    echo "测试运行..."
    if ./tb_crop_enhanced 2>&1 | grep -q "Usage:"; then
        success_msg "tb_crop_enhanced运行测试通过"
    else
        warning_msg "tb_crop_enhanced运行测试失败（可能需要输入参数）"
    fi
    
    return 0
}

# 显示使用帮助
show_help() {
    echo "HLS测试平台编译脚本"
    echo "==================="
    echo ""
    echo "使用方法: $0 [选项]"
    echo ""
    echo "选项:"
    echo "  -h, --help     显示此帮助信息"
    echo "  -c, --clean    清理编译文件"
    echo "  -q, --quick    快速编译（跳过详细检查）"
    echo ""
    echo "示例:"
    echo "  $0              # 完整编译流程"
    echo "  $0 --clean      # 清理编译文件"
    echo "  $0 --quick      # 快速编译"
}

# 主函数
main() {
    local clean_only=false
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
    
    echo "🚀 开始HLS测试平台编译流程"
    echo "==============================="
    
    # 检查依赖
    if ! check_dependencies; then
        exit 1
    fi
    
    # 清理旧文件
    clean_build
    
    # 编译测试平台
    if ! compile_testbenches; then
        exit 1
    fi
    
    # 验证结果
    if ! validate_build; then
        exit 1
    fi
    
    echo ""
    success_msg "🎉 HLS测试平台编译完成！"
    echo ""
    echo "💡 下一步建议:"
    echo "   1. 运行端到端测试: python3 python/tools/run_enhanced_test_with_compile.py"
    echo "   2. 验证编译结果: ./tb_crop_enhanced --help"
    echo "   3. 运行完整测试流程"
    
    exit 0
}

# 如果直接运行脚本
if [ "${BASH_SOURCE[0]}" == "${0}" ]; then
    main "$@"
fi