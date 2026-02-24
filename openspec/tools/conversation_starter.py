#!/usr/bin/env python3
"""
OpenSpec对话启动检查脚本
在每个新对话开始时运行，确保变更追踪机制正常工作
"""

import sys
import os
from pathlib import Path
from datetime import datetime

def check_openspec_setup():
    """检查OpenSpec设置是否完整"""
    project_root = Path("/home/sheldon/vibe-dvlp/hls")
    openspec_root = project_root / "openspec"
    
    checks = {
        "openspec_exists": openspec_root.exists(),
        "change_tracking_doc": (openspec_root / "CHANGE_TRACKING.md").exists(),
        "change_tracker_tool": (openspec_root / "tools" / "change_tracker.py").exists(),
        "file_recorder_tool": (openspec_root / "tools" / "file_change_recorder.py").exists(),
        "check_script": (project_root / "check_openspec_changes.sh").exists(),
    }
    
    return checks

def display_welcome_message():
    """显示欢迎信息和提醒"""
    print("🚀 OpenSpec 对话启动")
    print("=" * 50)
    print(f"📅 时间：{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("📝 变更追踪机制已激活")
    print("")

def run_openspec_check():
    """运行OpenSpec检查"""
    print("🔍 运行OpenSpec变更检查...")
    print("-" * 30)
    
    # 运行变更检测
    os.system("python3 openspec/tools/change_tracker.py")
    
    print("\n💡 提醒事项：")
    print("   ✅ 所有工程改动必须在OpenSpec文档中记录")
    print("   ✅ 使用change_tracker.py检查未记录变更")
    print("   ✅ 文件级变更使用file_change_recorder.py记录")
    print("   ✅ 定期验证文档一致性和完整性")

def show_quick_reference():
    """显示快速参考"""
    print("\n📖 快速参考：")
    print("-" * 30)
    print("检查变更：        python3 openspec/tools/change_tracker.py")
    print("记录文件变更：    python3 openspec/tools/file_change_recorder.py")
    print("运行完整检查：    bash check_openspec_changes.sh")
    print("查看追踪文档：    cat openspec/CHANGE_TRACKING.md")
    print("")

def main():
    """主函数"""
    # 显示欢迎信息
    display_welcome_message()
    
    # 检查设置完整性
    checks = check_openspec_setup()
    
    print("🔧 OpenSpec设置检查：")
    for check, status in checks.items():
        status_icon = "✅" if status else "❌"
        print(f"   {status_icon} {check}")
    
    # 如果有缺失，提醒修复
    if not all(checks.values()):
        print("\n⚠️  发现缺失组件，建议修复：")
        if not checks["change_tracking_doc"]:
            print("   - 创建openspec/CHANGE_TRACKING.md")
        if not checks["change_tracker_tool"]:
            print("   - 确保change_tracker.py存在")
        if not checks["file_recorder_tool"]:
            print("   - 确保file_change_recorder.py存在")
    
    # 运行变更检查
    run_openspec_check()
    
    # 显示快速参考
    show_quick_reference()
    
    print("🎯 准备就绪，可以开始工作！")
    print("提示：任何工程改动都记得更新OpenSpec文档哦 📚")

if __name__ == "__main__":
    main()