#!/bin/bash
# OpenSpec自动化检查脚本（已迁移到openspec/tools/scripts/）
# 新版本位置：openspec/tools/scripts/automated_check.sh
# 此文件保留用于向后兼容性

echo "⚠️  此脚本已迁移到 openspec/tools/scripts/automated_check.sh"
echo "🔄 正在重定向到新位置..."

# 调用新位置的脚本
if [ -f "openspec/tools/scripts/automated_check.sh" ]; then
    exec bash openspec/tools/scripts/automated_check.sh "$@"
else
    echo "❌ 新位置脚本不存在，请检查安装"
    exit 1
fi