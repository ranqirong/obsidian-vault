#!/bin/bash
# 任务3：招商合同每日同步
# 执行时间：每天 08:00

# 确保 PATH 包含 npx
export PATH="/usr/local/bin:$PATH"

# Python 依赖路径（pip prefix=/root/.openclaw 安装位置）
export PYTHONPATH="/root/.openclaw/local/lib/python3.11/dist-packages:${PYTHONPATH:-}"

echo "=========================================="
echo "任务3：招商合同每日同步"
echo "开始时间：$(date '+%Y-%m-%d %H:%M:%S')"
echo "=========================================="

# 设置工作目录
WORK_DIR="/root/.openclaw/workspace"
TASK_DIR="$WORK_DIR/2026-05-14-task-13"
SCRIPT_PATH="$TASK_DIR/franchising_daily_sync.py"
LOGS_DIR="$TASK_DIR/logs"

# 数据库配置
DB_HOST="uclaw-db.yjzf.com"
DB_PORT="3306"
DB_USER="ranqirong"
DB_PASS="ranqirong123"
DB_NAME="youju_data"

# MCP环境变量
export MCP_YJZF_API_KEY="token1"
export YJZF_ACCESS_TOKEN="sk-yjzf_1ajuTSsJAsy_L5ZgOZZlRn0_6EdCCbZ02id"

# 检查目录和文件是否存在
if [ ! -d "$TASK_DIR" ]; then
    echo "错误：任务目录不存在 $TASK_DIR"
    exit 1
fi

if [ ! -f "$SCRIPT_PATH" ]; then
    echo "错误：脚本文件不存在 $SCRIPT_PATH"
    echo "请上传脚本文件后再执行"
    exit 1
fi

# 创建日志目录
if [ ! -d "$LOGS_DIR" ]; then
    echo "创建日志目录：$LOGS_DIR"
    mkdir -p "$LOGS_DIR"
fi

# 测试数据库连接
echo "测试数据库连接..."
echo "主机：$DB_HOST:$DB_PORT"
echo "数据库：$DB_NAME"
echo "用户：$DB_USER"

# 使用Python测试连接
python3 -c "
import pymysql
try:
    conn = pymysql.connect(
        host='$DB_HOST',
        port=$DB_PORT,
        user='$DB_USER',
        password='$DB_PASS',
        database='$DB_NAME',
        connect_timeout=5
    )
    print('数据库连接成功！')
    conn.close()
except Exception as e:
    print(f'数据库连接失败：{e}')
    exit(1)
"

if [ $? -ne 0 ]; then
    echo "错误：无法连接到数据库，请检查："
    echo "1. 云端IP是否在数据库白名单中"
    echo "2. 数据库服务是否正常运行"
    exit 1
fi

# 检查npx是否可用
if ! command -v npx &> /dev/null; then
    echo "错误：npx 命令未找到，请确保 Node.js 已安装"
    exit 1
fi

echo "npx 版本：$(npx --version)"

# 执行Python脚本
cd "$TASK_DIR"
echo "正在执行 franchising_daily_sync.py..."
echo "日志目录：$LOGS_DIR"

python3 "$SCRIPT_PATH"

EXIT_CODE=$?
echo "脚本执行完成，退出码：$EXIT_CODE"

# 检查日志文件
if [ -d "$LOGS_DIR" ]; then
    LATEST_LOG=$(ls -t "$LOGS_DIR"/*.log 2>/dev/null | head -1)
    if [ -n "$LATEST_LOG" ]; then
        echo "最新日志文件：$LATEST_LOG"
        echo "日志内容（最后50行）："
        tail -50 "$LATEST_LOG"
    else
        echo "未找到日志文件"
    fi
fi

echo "=========================================="
echo "任务3执行完成"
echo "结束时间：$(date '+%Y-%m-%d %H:%M:%S')"
echo "=========================================="

exit $EXIT_CODE
