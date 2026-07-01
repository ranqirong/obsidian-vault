#!/usr/bin/env python3
"""
批量同步脚本 - 首次全量同步
"""
import subprocess
import calendar
import time
from datetime import date, timedelta

# 月份范围：2024年1月 ~ 昨天所在月
today = date.today()
yesterday = today - timedelta(days=1)

months_to_sync = []
for year in range(2024, yesterday.year + 1):
    start_month = 1 if year == 2024 else 1
    end_month = yesterday.month if year == yesterday.year else 12
    for month in range(start_month, end_month + 1):
        months_to_sync.append((year, month))

print(f"[INFO] 共需同步 {len(months_to_sync)} 个月份")
print(f"[INFO] 时间范围: 2024-01 至 {yesterday.year}-{yesterday.month:02d}")
print()

success_count = 0
fail_count = 0

for year, month in months_to_sync:
    print(f"\n{'='*60}")
    print(f"[SYNC] 开始同步 {year}-{month:02d}")
    print(f"{'='*60}")
    
    # 计算时间戳
    first_day = f"{year}{month:02d}01"
    last_day = calendar.monthrange(year, month)[1]
    last_day_str = f"{year}{month:02d}{last_day:02d}"
    
    # 调用 MCP 导出
    result = subprocess.run(
        ["python3", "-c", f"""
import asyncio
import json
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

async def main():
    server_params = StdioServerParameters(
        command="npx",
        args=["-y", "@yjzf/mcp-server-yjzf@0.2.8"],
        env={{"MCP_YJZF_API_KEY": "token1", "YJZF_ACCESS_TOKEN": "sk-yjzf_1ajuTSsJAsy_L5ZgOZZlRn0_6EdCCbZ02id"}}
    )
    
    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            
            # 计算时间戳
            import datetime
            start_dt = datetime.datetime({year}, {month}, 1, 0, 0, 0)
            last_day = {last_day}
            end_dt = datetime.datetime({year}, {month}, last_day, 23, 59, 59)
            
            start_ts = int(start_dt.timestamp() * 1000)
            end_ts = int(end_dt.timestamp() * 1000)
            
            result = await session.call_tool("overview_by_c", {{
                "startInclusive": start_ts,
                "endExclusive": end_ts
            }})
            
            for item in result.content:
                if hasattr(item, 'text'):
                    print(item.text)

asyncio.run(main())
        """],
        capture_output=True,
        text=True,
        timeout=120
    )
    
    if result.returncode != 0:
        print(f"[ERROR] MCP 调用失败: {result.stderr}")
        fail_count += 1
        continue
    
    # 解析输出获取文件路径
    output = result.stdout
    print(f"[MCP] 输出: {output.strip()}")
    
    # 提取文件路径
    import re
    match = re.search(r'文件路径:\s*(.+\.xlsx)', output)
    if not match:
        print(f"[ERROR] 无法提取文件路径")
        fail_count += 1
        continue
    
    excel_path = match.group(1).strip()
    print(f"[INFO] Excel路径: {excel_path}")
    
    # 同步到数据库
    result2 = subprocess.run(
        ["python3", "/root/.openclaw/workspace/city-flow-sync/sync_single_month.py", 
         excel_path, str(year), str(month)],
        capture_output=True,
        text=True,
        timeout=60
    )
    
    if result2.returncode == 0:
        print(f"[SUCCESS] {year}-{month:02d} 同步成功 ✓")
        success_count += 1
    else:
        print(f"[ERROR] {year}-{month:02d} 同步失败: {result2.stderr}")
        fail_count += 1
    
    # 短暂延迟
    time.sleep(1)

print(f"\n{'='*60}")
print(f"[SUMMARY] 同步完成: 成功 {success_count} 个, 失败 {fail_count} 个")
print(f"{'='*60}")
