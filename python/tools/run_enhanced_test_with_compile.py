#!/usr/bin/env python3
"""
Enhanced end-to-end test script with HLS compilation integration
包含HLS编译步骤的完整测试流程
"""

import os
import sys
import subprocess
import time
from pathlib import Path

def run_command(cmd, cwd=None):
    """Run command and return success status"""
    print(f"Running: {cmd}")
    result = subprocess.run(cmd, shell=True, cwd=cwd)
    return result.returncode == 0

def check_hls_binaries():
    """检查HLS二进制文件是否存在且是最新的"""
    project_root = Path(__file__).parent.parent.parent
    
    # 检查主要测试平台
    tb_enhanced = project_root / "tb_crop_enhanced"
    
    if not tb_enhanced.exists():
        print("⚠️  HLS测试平台未找到，需要重新编译")
        return False
    
    # 检查源文件修改时间
    src_files = [
        project_root / "src" / "hls" / "tb" / "tb_crop_enhanced.cpp",
        project_root / "src" / "hls" / "utils" / "json_crop_config.cpp",
        project_root / "src" / "hls" / "utils" / "pgm_ascii.cpp",
        project_root / "src" / "hls" / "isp_crop.cpp",
        project_root / "src" / "hls" / "isp_crop.hpp"
    ]
    
    # 获取二进制文件修改时间
    tb_mtime = tb_enhanced.stat().st_mtime
    
    # 检查源文件是否比二进制文件更新
    for src_file in src_files:
        if src_file.exists():
            src_mtime = src_file.stat().st_mtime
            if src_mtime > tb_mtime:
                print(f"⚠️  源文件 {src_file.name} 已修改，需要重新编译")
                return False
    
    print("✅ HLS二进制文件是最新的")
    return True

def compile_hls_if_needed():
    """如果需要，编译HLS模型"""
    project_root = Path(__file__).parent.parent.parent
    
    if check_hls_binaries():
        return True
    
    print("\n🔨 开始编译HLS模型...")
    
    # 检查编译脚本是否存在
    compile_script = project_root / "scripts" / "compile_hls.sh"
    if not compile_script.exists():
        print("❌ 编译脚本不存在，创建编译脚本...")
        create_compile_script()
    
    # 运行编译脚本
    if not run_command(f"bash scripts/compile_hls.sh", cwd=project_root):
        print("❌ HLS编译失败")
        return False
    
    print("✅ HLS编译完成")
    return True

def create_compile_script():
    """创建编译脚本（如果不存在）"""
    compile_script_content = '''#!/bin/bash
# 简化的HLS编译脚本

echo "🔧 编译HLS测试平台..."

# 编译tb_crop_enhanced
g++ -std=c++11 -I/usr/include -I/usr/local/include \
    src/hls/tb/tb_crop_enhanced.cpp \
    src/hls/utils/json_crop_config.cpp \
    src/hls/utils/pgm_ascii.cpp \
    -o tb_crop_enhanced \
    -pthread

echo "✅ 编译完成"
'''
    
    script_path = Path(__file__).parent.parent.parent / "scripts" / "compile_hls.sh"
    script_path.parent.mkdir(exist_ok=True)
    
    with open(script_path, 'w') as f:
        f.write(compile_script_content)
    
    # 设置执行权限
    os.chmod(script_path, 0o755)
    print(f"✅ 编译脚本已创建: {script_path}")

def main():
    project_root = Path(__file__).parent.parent.parent
    
    print("=== Enhanced Crop Module Test Suite (with HLS Compilation) ===")
    print("完整测试流程：编译 → 验证 → 随机化 → 执行 → 比对")
    
    # Step 0: 编译HLS模型（如果需要）
    print("\n0️⃣ 检查并编译HLS模型...")
    if not compile_hls_if_needed():
        return 1
    
    # Step 1: 验证增强配置
    print("\n1️⃣ 验证增强配置...")
    if not run_command(f"PYTHONPATH={project_root} python3 python/tools/validate_registers_enhanced.py --config data/crop_config_test.json --image-meta data/image_meta.json"):
        return 1
    
    # Step 2: 随机化配置
    print("\n2️⃣ 随机化配置...")
    if not run_command(f"PYTHONPATH={project_root} python3 python/tools/validate_registers_enhanced.py --config data/crop_config_test.json --image-meta data/image_meta.json --randomize --output data/crop_config_test_random.json"):
        return 1
    
    # Step 3: 运行Python模型
    print("\n3️⃣ 运行Python模型...")
    if not run_command(f"PYTHONPATH={project_root} python3 python/tools/run_crop_enhanced.py --meta data/image_meta.json --cfg data/crop_config_test_random.json --out data/out/crop_output_enhanced.pgm"):
        return 1
    
    # Step 4: 运行HLS模型
    print("\n4️⃣ 运行HLS模型...")
    if not run_command(f"cd data && ../tb_crop_enhanced image_meta.json crop_config_test_random.json ../data/out/crop_output_enhanced_hls.pgm"):
        return 1
    
    # Step 5: 比对结果
    print("\n5️⃣ 比对Python和HLS输出...")
    if not run_command(f"PYTHONPATH={project_root} python3 python/tools/c2c_compare.py --ref data/out/crop_output_enhanced.pgm --dut data/out/crop_output_enhanced_hls.pgm"):
        return 1
    
    # Step 6: 显示寄存器元数据
    print("\n6️⃣ 寄存器元数据摘要:")
    try:
        import json
        with open('data/crop_config_test_random.json') as f:
            config = json.load(f)
        for k, v in config['registers'].items():
            print(f"  {k}: {v['value']} [{v['min']}-{v['max']}] ({v['bits']} bits)")
    except Exception as e:
        print(f"显示寄存器摘要时出错: {e}")
    
    # Step 7: 生成测试报告
    print("\n7️⃣ 生成测试报告...")
    generate_test_report()
    
    print("\n🎉 === 增强测试套件完成 ===")
    print("✅ 寄存器元数据验证通过")
    print("✅ 智能随机化功能正常")
    print("✅ Python/HLS一致性验证通过")
    print("✅ HLS编译流程集成完成")
    print("✅ 端到端测试流程自动化")
    
    return 0

def generate_test_report():
    """生成测试报告"""
    report_file = f"/tmp/enhanced_test_report_{int(time.time())}.txt"
    
    try:
        with open(report_file, 'w') as f:
            f.write("增强型Crop模块测试报告\n")
            f.write("=====================\n")
            f.write(f"测试时间: {time.strftime('%Y-%m-%d %H:%M:%S')}\n\n")
            
            f.write("测试步骤:\n")
            f.write("1. HLS编译检查\n")
            f.write("2. 配置验证\n")
            f.write("3. 随机化配置\n")
            f.write("4. Python模型执行\n")
            f.write("5. HLS模型执行\n")
            f.write("6. 结果比对\n\n")
            
            f.write("验证项目:\n")
            f.write("✅ 寄存器元数据完整性\n")
            f.write("✅ 边界约束检查\n")
            f.write("✅ 智能随机化\n")
            f.write("✅ C2C一致性验证\n")
            f.write("✅ HLS编译流程\n\n")
            
            f.write("配置文件:\n")
            f.write("- 基础配置: data/crop_config_test.json\n")
            f.write("- 随机配置: data/crop_config_test_random.json\n")
            f.write("- 图像元数据: data/image_meta.json\n\n")
            
            f.write("输出文件:\n")
            f.write("- Python输出: data/out/crop_output_enhanced.pgm\n")
            f.write("- HLS输出: data/out/crop_output_enhanced_hls.pgm\n\n")
            
            f.write("建议:\n")
            f.write("1. 定期运行完整测试流程\n")
            f.write("2. 监控HLS代码变更对结果的影响\n")
            f.write("3. 扩展测试覆盖更多边界情况\n")
        
        print(f"✅ 测试报告已生成: {report_file}")
        
    except Exception as e:
        print(f"生成测试报告时出错: {e}")

if __name__ == '__main__':
    sys.exit(main())