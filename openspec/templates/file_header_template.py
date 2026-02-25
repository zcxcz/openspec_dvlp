#!/usr/bin/env python3
"""
文件头模板生成器
用于为Python文件生成标准化的文件头注释
"""

def generate_file_header(
    filename: str,
    description: str,
    author: str = "OpenSpec System",
    version: str = "1.0.0",
    created: str = None,
    modified: str = None,
    dependencies: list = None,
    notes: str = None
) -> str:
    """
    生成标准化的Python文件头
    
    Args:
        filename: 文件名
        description: 文件描述
        author: 作者
        version: 版本号
        created: 创建日期（YYYY-MM-DD格式）
        modified: 最后修改日期
        dependencies: 依赖列表
        notes: 额外说明
    
    Returns:
        格式化的文件头字符串
    """
    
    import datetime
    
    if created is None:
        created = datetime.date.today().strftime("%Y-%m-%d")
    
    if modified is None:
        modified = created
    
    header_lines = [
        f'"""',
        f'{filename}',
        f'',
        f'{description}',
        f'',
        f'Author: {author}',
        f'Version: {version}',
        f'Created: {created}',
        f'Modified: {modified}',
    ]
    
    if dependencies:
        header_lines.extend([
            f'',
            f'Dependencies:',
        ])
        for dep in dependencies:
            header_lines.append(f'    - {dep}')
    
    if notes:
        header_lines.extend([
            f'',
            f'Notes:',
            f'{notes}',
        ])
    
    header_lines.extend([
        f'"""',
        f'',
        f'import sys',
        f'import os',
        f'from pathlib import Path',
        f'',
        f'# 将项目根目录添加到Python路径',
        f'project_root = Path(__file__).parent.parent',
        f'sys.path.insert(0, str(project_root))',
        f'',
    ])
    
    return '\n'.join(header_lines)

def generate_openspec_file_header(
    filename: str,
    description: str,
    change_type: str = "enhancement",
    related_changes: list = None,
    **kwargs
) -> str:
    """
    为OpenSpec相关文件生成专门的文件头
    
    Args:
        filename: 文件名
        description: 文件描述
        change_type: 变更类型（enhancement/fix/refactor/docs）
        related_changes: 相关变更ID列表
        **kwargs: 其他参数传递给generate_file_header
    
    Returns:
        格式化的OpenSpec文件头字符串
    """
    
    base_header = generate_file_header(filename, description, **kwargs)
    
    # 添加OpenSpec特定的信息
    openspec_lines = [
        f'',
        f'# OpenSpec Change Tracking',
        f'# Change Type: {change_type}',
    ]
    
    if related_changes:
        openspec_lines.append(f'# Related Changes: {", ".join(related_changes)}')
    
    openspec_lines.extend([
        f'#',
        f'# This file is part of the OpenSpec change tracking system.',
        f'# Any modifications should be properly documented in the',
        f'# corresponding OpenSpec change records.',
        f'',
    ])
    
    # 在基础文件头后添加OpenSpec信息
    lines = base_header.split('\n')
    # 找到基础文件头的结束位置（"""之后）
    end_idx = -1
    for i, line in enumerate(lines):
        if line.strip() == '"""' and i > 0:
            end_idx = i + 1
            break
    
    if end_idx > 0:
        final_lines = lines[:end_idx] + openspec_lines + lines[end_idx:]
    else:
        final_lines = lines + openspec_lines
    
    return '\n'.join(final_lines)

# 示例用法
if __name__ == "__main__":
    # 标准文件头示例
    print("=== 标准文件头示例 ===")
    print(generate_file_header(
        "example_tool.py",
        "示例工具，用于演示文件头生成功能",
        author="开发团队",
        version="1.0.0",
        dependencies=["pathlib", "datetime"],
        notes="这是一个示例文件，展示了如何使用文件头生成器"
    ))
    
    print("\n" + "="*50 + "\n")
    
    # OpenSpec文件头示例
    print("=== OpenSpec文件头示例 ===")
    print(generate_openspec_file_header(
        "change_tracker.py",
        "OpenSpec变更追踪核心工具，用于检测和记录项目文件变更",
        change_type="enhancement",
        related_changes=["hls-isp-demo-c2c"],
        author="OpenSpec团队",
        version="2.0.0",
        dependencies=["json", "pathlib", "datetime", "hashlib"],
        notes="此工具是OpenSpec系统的核心组件，负责维护变更追踪的完整性"
    ))