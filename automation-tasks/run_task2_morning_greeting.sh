#!/bin/bash
# 任务2：优房业务线每日早安推送
# 执行时间：每天 07:00

echo "=========================================="
echo "任务2：优房业务线每日早安推送"
echo "开始时间：$(date '+%Y-%m-%d %H:%M:%S')"
echo "=========================================="

# 设置工作目录
WORK_DIR="/root/.openclaw/workspace"
SCRIPT_DIR="$WORK_DIR/Claw/脚本工具"
IMAGE_PATH="$SCRIPT_DIR/优房业务线上线下体系图.png"

# Webhook配置
WEBHOOK_URL="https://qyapi.weixin.qq.com/cgi-bin/webhook/send?key=3eecbb04-71ae-4438-b18d-bb7255620b43"

# 检查目录和文件是否存在
if [ ! -d "$SCRIPT_DIR" ]; then
    echo "错误：脚本目录不存在 $SCRIPT_DIR"
    exit 1
fi

if [ ! -f "$SCRIPT_DIR/send_daily_image.py" ]; then
    echo "错误：脚本文件不存在 $SCRIPT_DIR/send_daily_image.py"
    echo "请上传脚本文件后再执行"
    exit 1
fi

if [ ! -f "$IMAGE_PATH" ]; then
    echo "错误：图片文件不存在 $IMAGE_PATH"
    echo "请上传图片文件后再执行"
    exit 1
fi

# 执行Python脚本
cd "$WORK_DIR"
echo "正在执行 send_daily_image.py..."
echo "图片路径：$IMAGE_PATH"
echo "Webhook URL：$WEBHOOK_URL"

# 添加 requests 模块路径（pip 配置了 global.prefix=/root/.openclaw）
export PYTHONPATH="/root/.openclaw/local/lib/python3.11/dist-packages:$PYTHONPATH"

python3 "$SCRIPT_DIR/send_daily_image.py"

EXIT_CODE=$?
echo "脚本执行完成，退出码：$EXIT_CODE"

echo "=========================================="
echo "任务2执行完成"
echo "结束时间：$(date '+%Y-%m-%d %H:%M:%S')"
echo "=========================================="

exit $EXIT_CODE
