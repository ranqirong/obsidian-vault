#!/usr/bin/env python3
"""
自动批量导出泸州月度数据
"""

import subprocess
import json
import time
import os

# 月份定义
MONTHS = [
    ("2025-03", 1740758400000, 1743436799999),
    ("2025-04", 1743436800000, 1746028799999),
    ("2025-05", 1746028800000, 1748707199999),
    ("2025-06", 1748707200000, 1751299199999),
    ("2025-07", 1751299200000, 1753977599999),
    ("2025-08", 1753977600000, 1756655999999),
    ("2025-09", 1756656000000, 1759247999999),
    ("2025-10", 1759248000000, 1761926399999),
    ("2025-11", 1761926400000, 1764518399999),
    ("2025-12", 1764518400000, 1767196799999),
    ("2026-01", 1767196800000, 1769875199999),
    ("2026-02", 1769875200000, 1772294399999),
    ("2026-03", 1772294400000, 1774972799999),
    ("2026-04", 1774972800000, 1777564799999),
    ("2026-05", 1777564800000, 1779724799999),
]

CODES = ["12513_0","2513_1","2513_2","2513_3","2658","2659","2660","2661","2662","2663","2664","2665","1389","1391","1392","11418","1530","1557","1558","1615","700","701","702","703","704","705","706","707","708","2101","2102","12103_-1","12103_1","12103_2","12103_3","12103_0","2110","2111","2112","2113","2114","2115","2106","2107","12251_0","12251_1","12251_2","12251_3"]

def export_month(month, start_ts, end_ts):
    """导出单月数据"""
    print(f"导出 {month} 数据...")
    
    result = subprocess.run(
        ["yjzf_mcp", "call", "count_all_statement", 
         json.dumps({
             "branchIds": ["752245813734285440"],
             "statisticsScope": 5,
             "agentCodeQueries": CODES,
             "startTime": start_ts,
             "endTime": end_ts
         })],
        capture_output=True,
        text=True
    )
    
    output_dir = f"/root/.openclaw/workspace/luzhou_monthly_data/{month}"
    os.makedirs(output_dir, exist_ok=True)
    
    with open(f"{output_dir}/export.log", "w") as f:
        f.write(result.stdout)
        f.write(result.stderr)
    
    print(f"  {month} 导出完成")
    return result.returncode == 0

print("=== 开始批量导出 ===")
print(f"共 {len(MONTHS)} 个月需要导出\n")

success_count = 0
for month, start_ts, end_ts in MONTHS:
    if export_month(month, start_ts, end_ts):
        success_count += 1
    time.sleep(1)

print(f"\n=== 导出完成: {success_count}/{len(MONTHS)} 成功 ===")
