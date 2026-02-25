#!/usr/bin/env python3
"""
OpenSpec变更检测工具
用于检查工程改动是否已在OpenSpec文档中记录
"""

import os
import json
import hashlib
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Set

class OpenSpecChangeTracker:
    def __init__(self, project_root: str = "/home/sheldon/vibe-dvlp/hls"):
        self.project_root = Path(project_root)
        self.openspec_root = self.project_root / "openspec"
        self.tracking_file = self.openspec_root / "change_tracking.json"
        self.file_hashes = {}
        self.load_tracking_data()
        
    def load_tracking_data(self):
        """加载变更追踪数据"""
        if self.tracking_file.exists():
            with open(self.tracking_file, 'r') as f:
                data = json.load(f)
                self.file_hashes = data.get("file_hashes", {})
        else:
            self.file_hashes = {}
            
    def save_tracking_data(self):
        """保存变更追踪数据"""
        data = {
            "last_check": datetime.now().isoformat(),
            "file_hashes": self.file_hashes
        }
        with open(self.tracking_file, 'w') as f:
            json.dump(data, f, indent=2)
            
    def calculate_file_hash(self, file_path: Path) -> str:
        """计算文件哈希值"""
        try:
            with open(file_path, 'rb') as f:
                return hashlib.md5(f.read()).hexdigest()
        except Exception:
            return ""
            
    def get_monitored_files(self) -> List[Path]:
        """获取需要监控的文件列表"""
        patterns = [
            "data/*.json",
            "python/tools/*.py", 
            "src/hls/tb/*.cpp",
            "src/hls/*.cpp",
            "src/hls/*.h",
            "openspec/changes/*/*.md",
            "Makefile",
            "*.sh",
            "requirements.txt"
        ]
        
        files = []
        for pattern in patterns:
            files.extend(self.project_root.glob(pattern))
        
        return [f for f in files if f.is_file()]
        
    def check_changes(self) -> Dict[str, List[str]]:
        """检查未记录的变更"""
        current_files = self.get_monitored_files()
        current_hashes = {str(f.relative_to(self.project_root)): self.calculate_file_hash(f) 
                         for f in current_files}
        
        changed_files = []
        new_files = []
        
        # 检查变更的文件
        for file_path, current_hash in current_hashes.items():
            old_hash = self.file_hashes.get(file_path)
            if old_hash and old_hash != current_hash:
                changed_files.append(file_path)
            elif not old_hash:
                new_files.append(file_path)
                
        # 更新哈希记录
        self.file_hashes = current_hashes
        self.save_tracking_data()
        
        return {
            "changed": changed_files,
            "new": new_files,
            "total_monitored": len(current_files)
        }
        
    def check_openspec_documentation(self) -> Dict[str, bool]:
        """检查OpenSpec文档完整性"""
        checks = {
            "proposal_updated": False,
            "design_updated": False, 
            "tasks_updated": False,
            "change_tracking_exists": False
        }
        
        # 检查最近的文档更新
        change_tracking = self.openspec_root / "CHANGE_TRACKING.md"
        checks["change_tracking_exists"] = change_tracking.exists()
        
        # 检查proposal.md中的新capabilities
        proposal_file = self.openspec_root / "changes" / "hls-isp-demo-c2c" / "proposal.md"
        if proposal_file.exists():
            content = proposal_file.read_text()
            checks["proposal_updated"] = "register-metadata" in content
            
        # 检查design.md中的验证框架
        design_file = self.openspec_root / "changes" / "hls-isp-demo-c2c" / "design.md"
        if design_file.exists():
            content = design_file.read_text()
            checks["design_updated"] = "寄存器元数据验证框架" in content
            
        # 检查tasks.md完成状态
        tasks_file = self.openspec_root / "changes" / "hls-isp-demo-c2c" / "tasks.md"
        if tasks_file.exists():
            content = tasks_file.read_text()
            checks["tasks_updated"] = "[x]" in content and "[ ]" not in content
            
        return checks
        
    def generate_reminder(self) -> str:
        """生成变更记录提醒"""
        changes = self.check_changes()
        docs = self.check_openspec_documentation()
        
        reminders = []
        
        if changes["changed"] or changes["new"]:
            reminders.append("🚨 检测到文件变更，需要更新OpenSpec记录：")
            
            if changes["new"]:
                reminders.append(f"📄 新增文件：{len(changes['new'])}个")
                for f in changes["new"][:5]:  # 显示前5个
                    reminders.append(f"   - {f}")
                    
            if changes["changed"]:
                reminders.append(f"✏️  修改文件：{len(changes['changed'])}个")
                for f in changes["changed"][:5]:  # 显示前5个
                    reminders.append(f"   - {f}")
                    
        # 文档完整性检查
        missing_docs = []
        if not docs["change_tracking_exists"]:
            missing_docs.append("变更追踪机制文档")
        if not docs["proposal_updated"]:
            missing_docs.append("proposal.md中的新capabilities")
        if not docs["design_updated"]:
            missing_docs.append("design.md中的验证框架")
        if not docs["tasks_updated"]:
            missing_docs.append("tasks.md中的完成状态")
            
        if missing_docs:
            reminders.append(f"📋 缺失文档更新：{', '.join(missing_docs)}")
            
        if not reminders:
            reminders.append("✅ 所有变更已正确记录，OpenSpec文档完整")
            
        return "\n".join(reminders)
        
    def create_change_record(self, change_type: str, description: str, 
                           files_affected: List[str], verification_status: str = "待验证") -> str:
        """创建变更记录模板"""
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M")
        
        record = f"""## 变更记录
- {timestamp}: {change_type} - {description}
  - 影响文件：{', '.join(files_affected)}
  - 验证状态：{verification_status}
  - 技术细节：
    - [详细描述变更内容]
    - [实现方式和技术选型]
    - [性能影响和兼容性考虑]
"""
        return record

def main():
    """主函数：运行变更检测"""
    tracker = OpenSpecChangeTracker()
    
    print("🔍 OpenSpec 变更检测工具")
    print("=" * 50)
    
    # 检查变更
    reminder = tracker.generate_reminder()
    print(reminder)
    
    # 显示统计信息
    changes = tracker.check_changes()
    print(f"\n📊 统计信息：")
    print(f"   监控文件数：{changes['total_monitored']}")
    print(f"   新增文件：{len(changes['new'])}")
    print(f"   修改文件：{len(changes['changed'])}")
    
    print("\n💡 使用建议：")
    print("   1. 每次改动后运行本工具检查记录完整性")
    print("   2. 使用create_change_record()生成标准化记录模板")
    print("   3. 定期验证所有变更已正确归档到OpenSpec文档")

if __name__ == "__main__":
    main()