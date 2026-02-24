#!/usr/bin/env python3
"""
OpenSpec变更追踪集成模块
用于在对话开始时自动运行检查和提醒
"""

import os
import sys
from pathlib import Path
import subprocess
from datetime import datetime

def run_openspec_check():
    """运行OpenSpec变更检查"""
    try:
        result = subprocess.run([
            "python3", "openspec/tools/change_tracker.py"
        ], capture_output=True, text=True, cwd="/home/sheldon/vibe-dvlp/hls")
        
        if result.returncode == 0:
            return result.stdout, result.stderr, True
        else:
            return result.stdout, result.stderr, False
    except Exception as e:
        return "", str(e), False

def check_conversation_context():
    """检查对话上下文和变更状态"""
    project_root = Path("/home/sheldon/vibe-dvlp/hls")
    
    # 检查关键文件是否存在
    key_files = {
        "变更追踪文档": project_root / "openspec" / "CHANGE_TRACKING.md",
        "变更检测工具": project_root / "openspec" / "tools" / "change_tracker.py", 
        "文件记录工具": project_root / "openspec" / "tools" / "file_change_recorder.py",
        "自动化检查": project_root / "automated_openspec_check.sh"
    }
    
    status = {}
    for name, file_path in key_files.items():
        status[name] = file_path.exists()
    
    return status

def generate_reminder_message():
    """生成提醒消息"""
    # 运行变更检查
    stdout, stderr, success = run_openspec_check()
    
    # 检查系统状态
    context_status = check_conversation_context()
    
    message = []
    message.append("🚀 OpenSpec 变更追踪系统")
    message.append("=" * 40)
    message.append(f"📅 {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    message.append("")
    
    # 系统状态
    all_ready = all(context_status.values())
    if all_ready:
        message.append("✅ 变更追踪系统已就绪")
    else:
        message.append("⚠️  发现缺失组件：")
        for component, ready in context_status.items():
            if not ready:
                message.append(f"   ❌ {component}")
    
    message.append("")
    
    # 变更检查结果
    if success:
        # 解析检查结果
        if "未记录变更" in stdout:
            message.append("🚨 检测到未记录变更！")
            message.append("💡 建议操作：")
            message.append("   1. 使用 file_change_recorder.py 记录变更")
            message.append("   2. 更新相关 OpenSpec 文档")
            message.append("   3. 重新验证变更记录完整性")
        elif "所有变更已正确记录" in stdout:
            message.append("✅ 所有变更已正确记录")
        else:
            message.append("ℹ️  变更状态需要人工确认")
    else:
        message.append("❌ 变更检查失败")
        if stderr:
            message.append(f"错误信息：{stderr}")
    
    message.append("")
    message.append("📖 快速参考：")
    message.append("   检查变更：python3 openspec/tools/change_tracker.py")
    message.append("   记录变更：python3 openspec/tools/file_change_recorder.py")
    message.append("   完整检查：bash automated_openspec_check.sh")
    
    return "\n".join(message)

def main():
    """主函数 - 在对话开始时调用"""
    print(generate_reminder_message())
    print("\n🎯 准备开始工作！记得所有改动都要记录到OpenSpec文档中哦 📚")

if __name__ == "__main__":
    main()