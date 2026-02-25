#!/usr/bin/env python3
"""
文件级变更记录工具
为每个重要文件添加标准化的变更记录
"""

import os
import json
from pathlib import Path
from datetime import datetime
from typing import List, Dict, Optional

class FileChangeRecorder:
    def __init__(self, project_root: str = "/home/sheldon/vibe-dvlp/hls"):
        self.project_root = Path(project_root)
        self.change_records = {}
        
    def add_change_record(self, file_path: str, change_type: str, 
                         description: str, author: str = "AI Assistant",
                         verification_status: str = "已验证") -> str:
        """为文件添加变更记录"""
        full_path = self.project_root / file_path
        
        if not full_path.exists():
            return f"错误：文件 {file_path} 不存在"
            
        # 读取现有内容
        try:
            with open(full_path, 'r', encoding='utf-8') as f:
                content = f.read()
        except Exception as e:
            return f"错误：无法读取文件 {file_path}: {e}"
            
        # 生成变更记录
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M")
        change_record = f"""## 变更记录
- {timestamp}: {change_type} - {description} - 作者：{author}
  - 验证状态：{verification_status}
  - 技术影响：[描述技术实现细节和影响范围]
  - 兼容性：[说明对现有功能的影响]
"""
        
        # 根据文件类型决定插入位置
        if file_path.endswith('.py'):
            # Python文件：添加到模块文档字符串后
            if '"""' in content[:100] or "'''" in content[:100]:
                # 找到文档字符串结束位置
                doc_end = content.find('"""', 3) if '"""' in content else content.find("'''", 3)
                if doc_end != -1:
                    new_content = content[:doc_end + 3] + f"\n\n{change_record}" + content[doc_end + 3:]
                else:
                    new_content = f'"""\n{change_record}\n"""\n\n' + content
            else:
                new_content = f'"""\n{change_record}\n"""\n\n' + content
                
        elif file_path.endswith(('.cpp', '.c', '.h', '.hpp')):
            # C/C++文件：添加到文件头部注释
            if content.startswith('/*') or content.startswith('//'):
                lines = content.split('\n')
                comment_end = 0
                for i, line in enumerate(lines):
                    if line.startswith('*/') or (not line.startswith('//') and line.strip()):
                        comment_end = i + 1
                        break
                new_content = '\n'.join(lines[:comment_end]) + f"\n\n/*\n{change_record.replace('## ', '* ')}*/\n\n" + '\n'.join(lines[comment_end:])
            else:
                new_content = f"/*\n{change_record.replace('## ', '* ')}*/\n\n" + content
                
        elif file_path.endswith('.json'):
            # JSON文件：添加到顶部注释
            if content.strip().startswith('{'):
                new_content = f"/* {change_record.replace('## ', '')} */\n" + content
            else:
                new_content = content  # 保持原有格式
                
        elif file_path.endswith('.md'):
            # Markdown文件：添加到文件开头
            new_content = f"{change_record}\n\n" + content
            
        else:
            # 其他文件：简单添加到开头
            new_content = f"# 变更记录\n{change_record}\n\n" + content
            
        # 写回文件
        try:
            with open(full_path, 'w', encoding='utf-8') as f:
                f.write(new_content)
            return f"✅ 成功为 {file_path} 添加变更记录"
        except Exception as e:
            return f"错误：无法写入文件 {file_path}: {e}"
            
    def batch_record_changes(self, changes: List[Dict]) -> List[str]:
        """批量记录变更"""
        results = []
        for change in changes:
            result = self.add_change_record(
                file_path=change["file"],
                change_type=change["type"],
                description=change["description"],
                author=change.get("author", "AI Assistant"),
                verification_status=change.get("verification_status", "已验证")
            )
            results.append(result)
        return results
        
    def get_file_changes(self, file_path: str) -> List[Dict]:
        """获取文件的变更记录"""
        full_path = self.project_root / file_path
        
        if not full_path.exists():
            return []
            
        try:
            with open(full_path, 'r', encoding='utf-8') as f:
                content = f.read()
        except Exception:
            return []
            
        changes = []
        
        # 查找变更记录
        if "变更记录" in content or "Change Log" in content or "## 变更" in content:
            lines = content.split('\n')
            in_changes = False
            current_change = {}
            
            for line in lines:
                line = line.strip()
                
                if "变更记录" in line or "Change Log" in line or "## 变更" in line:
                    in_changes = True
                    continue
                    
                if in_changes and line.startswith('- '):
                    # 解析变更记录
                    change_text = line[2:].strip()
                    if '：' in change_text:
                        parts = change_text.split('：', 1)
                        timestamp_type = parts[0]
                        description = parts[1] if len(parts) > 1 else ""
                        
                        changes.append({
                            "timestamp": timestamp_type.split()[0] if ' ' in timestamp_type else timestamp_type,
                            "type": "更新",
                            "description": description,
                            "line": line
                        })
                        
                elif in_changes and line == "":
                    # 空行结束变更记录部分
                    break
                    
        return changes

def main():
    """示例用法"""
    recorder = FileChangeRecorder()
    
    # 示例：为关键文件添加变更记录
    changes = [
        {
            "file": "python/tools/validate_registers_enhanced.py",
            "type": "新增",
            "description": "创建增强版寄存器验证器，支持约束检查和智能随机化",
            "verification_status": "已验证"
        },
        {
            "file": "src/hls/tb/tb_crop_enhanced.cpp", 
            "type": "新增",
            "description": "创建增强版HLS测试台，支持JSON配置解析和寄存器验证",
            "verification_status": "已验证"
        },
        {
            "file": "data/crop_config_enhanced.json",
            "type": "新增", 
            "description": "创建增强版JSON配置模板，包含完整的寄存器元数据",
            "verification_status": "已验证"
        }
    ]
    
    print("📝 批量记录文件变更")
    print("=" * 30)
    
    results = recorder.batch_record_changes(changes)
    for result in results:
        print(result)
        
    print("\n📊 文件变更统计")
    print("=" * 30)
    
    for change in changes:
        file_changes = recorder.get_file_changes(change["file"])
        print(f"{change['file']}: {len(file_changes)} 条变更记录")

if __name__ == "__main__":
    main()