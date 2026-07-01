#!/bin/bash
# 任务1：业务策略中心每日文件学习
# 执行时间：每天 09:00

echo "=========================================="
echo "任务1：业务策略中心每日文件学习"
echo "开始时间：$(date '+%Y-%m-%d %H:%M:%S')"
echo "=========================================="

# 设置工作目录
WORK_DIR="/root/.openclaw/workspace"
SCRIPT_DIR="$WORK_DIR/Claw/脚本工具"
OUTPUT_DIR="$WORK_DIR/Claw/.learning_output"

# 检查目录是否存在
if [ ! -d "$SCRIPT_DIR" ]; then
    echo "错误：脚本目录不存在 $SCRIPT_DIR"
    exit 1
fi

if [ ! -d "$OUTPUT_DIR" ]; then
    echo "创建输出目录：$OUTPUT_DIR"
    mkdir -p "$OUTPUT_DIR"
fi

# 检查Python脚本是否存在（优先使用云端适配版）
SCRIPT_FILE="$SCRIPT_DIR/batch_learn_files_v2_cloud.py"
if [ ! -f "$SCRIPT_FILE" ]; then
    SCRIPT_FILE="$SCRIPT_DIR/batch_learn_files_v2.py"
fi

if [ ! -f "$SCRIPT_FILE" ]; then
    echo "错误：脚本文件不存在"
    echo "请上传脚本文件后再执行"
    exit 1
fi

# 执行Python脚本
cd "$WORK_DIR"
echo "正在执行 $(basename $SCRIPT_FILE)..."
python3 "$SCRIPT_FILE"

EXIT_CODE=$?
echo "脚本执行完成，退出码：$EXIT_CODE"

# 检查是否有新学习的内容
if [ -d "$OUTPUT_DIR" ]; then
    LATEST_FILE=$(ls -t "$OUTPUT_DIR"/*.md 2>/dev/null | head -1)
    if [ -n "$LATEST_FILE" ]; then
        echo "检测到学习输出文件：$LATEST_FILE"
        echo "文件大小：$(stat -c%s "$LATEST_FILE") 字节"
        echo "修改时间：$(stat -c%y "$LATEST_FILE")"
    else
        echo "未检测到新的学习输出文件"
    fi
fi

echo "=========================================="
echo "任务1执行完成"
echo "结束时间：$(date '+%Y-%m-%d %H:%M:%S')"
echo "=========================================="

exit $EXIT_CODE
