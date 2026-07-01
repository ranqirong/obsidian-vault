#!/bin/bash
# 城市流量数据同步脚本
# 用法: ./run_sync.sh <full_sync|incremental_sync|check|retry>

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
LOG_FILE="$SCRIPT_DIR/logs/sync_$(date +%Y%m%d_%H%M%S).log"

echo "=========================================="
echo "城市流量数据同步任务"
echo "执行时间: $(date '+%Y-%m-%d %H:%M:%S')"
echo "执行命令: $1"
echo "=========================================="

cd "$SCRIPT_DIR"

# 检查参数
if [ -z "$1" ]; then
    echo "错误: 请指定执行命令"
    echo "用法: $0 <full_sync|incremental_sync|check|retry>"
    exit 1
fi

# 执行Python脚本
python3 city_flow_sync.py "$1" 2>&1 | tee -a "$LOG_FILE"

EXIT_CODE=${PIPESTATUS[0]}

echo ""
echo "=========================================="
echo "任务完成"
echo "退出码: $EXIT_CODE"
echo "日志文件: $LOG_FILE"
echo "=========================================="

exit $EXIT_CODE
