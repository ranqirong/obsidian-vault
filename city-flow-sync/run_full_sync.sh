#!/bin/bash
# 首次全量同步 - 后台执行

cd /root/.openclaw/workspace/city-flow-sync

LOG_FILE="logs/full_sync_$(date +%Y%m%d_%H%M%S).log"
mkdir -p logs

echo "==========================================" | tee -a "$LOG_FILE"
echo "首次全量同步开始" | tee -a "$LOG_FILE"
echo "开始时间: $(date '+%Y-%m-%d %H:%M:%S')" | tee -a "$LOG_FILE"
echo "==========================================" | tee -a "$LOG_FILE"

# 月份列表（2024年1月 ~ 2026年5月）
months=(
    "2024 1" "2024 2" "2024 3" "2024 4" "2024 5" "2024 6"
    "2024 7" "2024 8" "2024 9" "2024 10" "2024 11" "2024 12"
    "2025 1" "2025 2" "2025 3" "2025 4" "2025 5" "2025 6"
    "2025 7" "2025 8" "2025 9" "2025 10" "2025 11" "2025 12"
    "2026 1" "2026 2" "2026 3" "2026 4" "2026 5"
)

success=0
failed=0

for month in "${months[@]}"; do
    read year mon <<< "$month"
    
    echo "" | tee -a "$LOG_FILE"
    echo "==========================================" | tee -a "$LOG_FILE"
    echo "同步: ${year}-${mon}" | tee -a "$LOG_FILE"
    echo "==========================================" | tee -a "$LOG_FILE"
    
    # 调用 MCP 导出
    python3 << PYEOF 2>&1 | tee -a "$LOG_FILE"
import asyncio
import json
import sys
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
import datetime
import calendar

async def main():
    year = $year
    month = $mon
    
    server_params = StdioServerParameters(
        command="npx",
        args=["-y", "@yjzf/mcp-server-yjzf@0.2.8"],
        env={"MCP_YJZF_API_KEY": "token1", "YJZF_ACCESS_TOKEN": "sk-yjzf_1ajuTSsJAsy_L5ZgOZZlRn0_6EdCCbZ02id"}
    )
    
    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            
            start_dt = datetime.datetime(year, month, 1, 0, 0, 0)
            last_day = calendar.monthrange(year, month)[1]
            end_dt = datetime.datetime(year, month, last_day, 23, 59, 59)
            
            start_ts = int(start_dt.timestamp() * 1000)
            end_ts = int(end_dt.timestamp() * 1000)
            
            result = await session.call_tool("overview_by_c", {
                "startInclusive": start_ts,
                "endExclusive": end_ts
            })
            
            for item in result.content:
                if hasattr(item, 'text'):
                    print(item.text)

asyncio.run(main())
PYEOF
    
    MCP_EXIT=${PIPESTATUS[0]}
    
    if [ $MCP_EXIT -ne 0 ]; then
        echo "[ERROR] MCP 调用失败" | tee -a "$LOG_FILE"
        ((failed++))
        continue
    fi
    
    # 获取最新生成的文件
    LATEST_FILE=$(ls -t /root/mcp-server-yjzf/data/*城市流量数据报告.xlsx 2>/dev/null | head -1)
    
    if [ -z "$LATEST_FILE" ]; then
        echo "[ERROR] 未找到Excel文件" | tee -a "$LOG_FILE"
        ((failed++))
        continue
    fi
    
    echo "[INFO] Excel文件: $LATEST_FILE" | tee -a "$LOG_FILE"
    
    # 同步到数据库
    python3 sync_single_month.py "$LATEST_FILE" $year $mon 2>&1 | tee -a "$LOG_FILE"
    
    if [ ${PIPESTATUS[0]} -eq 0 ]; then
        echo "[SUCCESS] ${year}-${mon} 同步成功" | tee -a "$LOG_FILE"
        ((success++))
    else
        echo "[ERROR] ${year}-${mon} 同步失败" | tee -a "$LOG_FILE"
        ((failed++))
    fi
    
    # 延迟1秒
    sleep 1
done

echo "" | tee -a "$LOG_FILE"
echo "==========================================" | tee -a "$LOG_FILE"
echo "全量同步完成" | tee -a "$LOG_FILE"
echo "成功: $success, 失败: $failed" | tee -a "$LOG_FILE"
echo "结束时间: $(date '+%Y-%m-%d %H:%M:%S')" | tee -a "$LOG_FILE"
echo "日志: $LOG_FILE" | tee -a "$LOG_FILE"
echo "==========================================" | tee -a "$LOG_FILE"

# 发送通知
python3 << PYEOF
import requests

webhook_url = "https://qyapi.weixin.qq.com/cgi-bin/webhook/send?key=73f79b…ed2"
message = f"城市流量数据全量同步完成\\n成功: {success} 个月\\n失败: {failed} 个月"

try:
    resp = requests.post(webhook_url, json={"msgtype": "text", "text": {"content": message}}, timeout=10)
    print(f"通知发送结果: {resp.status_code}")
except Exception as e:
    print(f"通知发送失败: {e}")
PYEOF
