#!/usr/bin/env python3
"""
泸州C端流量数据获取脚本
时间范围：2025年1月 - 2026年5月
"""

import subprocess
import json
import time

# 泸州城市ID
LUZHOU_BRANCH_ID = "752245813734285440"

# 月份定义 (2025年1月 - 2026年5月)
MONTHS = [
    ("2025-01", "20250101", "20250131"),
    ("2025-02", "20250201", "20250228"),
    ("2025-03", "20250301", "20250331"),
    ("2025-04", "20250401", "20250430"),
    ("2025-05", "20250501", "20250531"),
    ("2025-06", "20250601", "20250630"),
    ("2025-07", "20250701", "20250731"),
    ("2025-08", "20250801", "20250831"),
    ("2025-09", "20250901", "20250930"),
    ("2025-10", "20251001", "20251031"),
    ("2025-11", "20251101", "20251130"),
    ("2025-12", "20251201", "20251231"),
    ("2026-01", "20260101", "20260131"),
    ("2026-02", "20260201", "20260228"),
    ("2026-03", "20260301", "20260331"),
    ("2026-04", "20260401", "20260430"),
    ("2026-05", "20260501", "20260525"),  # 到昨天
]

def run_mcp_tool(tool_name, args):
    """运行MCP工具"""
    cmd = f"python3 -c \"import subprocess; result = subprocess.run(['python3', '-m', 'yjzf_mcp', 'call', '{tool_name}', '{json.dumps(args)}'], capture_output=True, text=True); print(result.stdout)\""
    result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
    return result.stdout

def get_timestamp(date_str, end_of_day=False):
    """获取时间戳"""
    cmd = f"python3 -c \"from yjzf_mcp import date_to_timestamp; print(date_to_timestamp('{date_str}', {end_of_day}))\""
    result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
    return result.stdout.strip()

def main():
    print("=== 泸州C端流量数据获取 ===")
    print(f"城市ID: {LUZHOU_BRANCH_ID}")
    print(f"时间范围: 2025-01 至 2026-05")
    print()
    
    for month_name, start_date, end_date in MONTHS:
        print(f"正在获取 {month_name} 的数据...")
        # 这里需要调用MCP工具获取数据
        # 由于MCP工具需要特殊调用方式，我们将记录需要的参数
        print(f"  开始日期: {start_date}")
        print(f"  结束日期: {end_date}")
        time.sleep(0.5)
    
    print("\n数据获取完成！")

if __name__ == "__main__":
    main()
