#!/bin/bash
# 任务：每日聊天记录关键信息提取归档
# 执行时间：每天 00:00
# 功能：提取前一天的关键信息，生成结构化记忆文档

set -e

WORK_DIR="/root/.openclaw/workspace"
MEMORY_DIR="$WORK_DIR/memory"
SESSIONS_DIR="/root/.openclaw/agents/main/sessions"
SCRIPT_DIR="$WORK_DIR/automation-tasks"
LOG_FILE="$SCRIPT_DIR/logs/chat_archive.log"

# 获取昨天日期
YESTERDAY=$(date -d "yesterday" +%Y-%m-%d)

echo "==========================================" >> "$LOG_FILE"
echo "任务：每日关键信息提取归档" >> "$LOG_FILE"
echo "执行时间：$(date '+%Y-%m-%d %H:%M:%S')" >> "$LOG_FILE"
echo "归档日期：$YESTERDAY" >> "$LOG_FILE"
echo "==========================================" >> "$LOG_FILE"

mkdir -p "$SCRIPT_DIR/logs"
mkdir -p "$MEMORY_DIR"

# 创建 Python 脚本进行关键信息提取
python3 << EOF
import json
import os
import glob
import re
from datetime import datetime
from collections import defaultdict

def extract_key_info(text):
    """从消息中提取关键信息"""
    key_info = {
        'decisions': [],      # 重要决策
        'rules': [],          # 规则更新
        'configs': [],        # 配置变更
        'tasks': [],          # 任务创建/更新
        'data_updates': [],   # 数据更新
        'issues': [],         # 问题修复
        'others': []          # 其他重要信息
    }
    
    # 决策类关键词
    if any(kw in text for kw in ['决定', '确定', '确认', '通过', '批准', '同意']):
        key_info['decisions'].append(text[:300])
    
    # 规则类关键词
    if any(kw in text for kw in ['规则', '规定', '必须', '禁止', '要求', 'MEMORY.md', '长期记忆']):
        key_info['rules'].append(text[:300])
    
    # 配置类关键词
    if any(kw in text for kw in ['配置', '数据库', '连接', '密码', 'token', 'secret', 'API']):
        key_info['configs'].append(text[:200])
    
    # 任务类关键词
    if any(kw in text for kw in ['任务', '定时', 'cron', '自动化', '同步']):
        key_info['tasks'].append(text[:300])
    
    # 数据更新类关键词
    if any(kw in text for kw in ['同步', '导出', '更新', '修改', '修复', '数据']):
        key_info['data_updates'].append(text[:300])
    
    # 问题修复类关键词
    if any(kw in text for kw in ['修复', '解决', 'bug', '问题', '错误', '失败']):
        key_info['issues'].append(text[:300])
    
    return key_info

def process_messages(file_path):
    """处理单个会话文件"""
    key_infos = []
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            for line in f:
                try:
                    data = json.loads(line.strip())
                    if data.get('type') != 'message':
                        continue
                    
                    msg = data.get('message', {})
                    role = msg.get('role')
                    if role not in ['user', 'assistant']:
                        continue
                    
                    content = msg.get('content', '')
                    if isinstance(content, list):
                        text = ''.join([item.get('text', '') for item in content if isinstance(item, dict)])
                    else:
                        text = str(content)
                    
                    # 过滤系统消息
                    if not text or text.startswith('[cron:') or text.startswith('[Inter-session') or \
                       text.startswith('[OpenClaw heartbeat') or text.strip() == 'HEARTBEAT_OK':
                        continue
                    
                    # 提取关键信息
                    info = extract_key_info(text)
                    if any(info.values()):
                        key_infos.append({
                            'role': role,
                            'timestamp': data.get('timestamp', ''),
                            'info': info,
                            'preview': text[:200] + '...' if len(text) > 200 else text
                        })
                        
                except json.JSONDecodeError:
                    continue
    except Exception as e:
        print(f"Error reading {file_path}: {e}")
    
    return key_infos

# 获取昨天的会话文件
yesterday = "$YESTERDAY"
sessions_dir = "/root/.openclaw/agents/main/sessions"
session_files = glob.glob(f'{sessions_dir}/*.jsonl')

all_key_infos = []
for file_path in session_files:
    try:
        mtime = os.path.getmtime(file_path)
        file_date = datetime.fromtimestamp(mtime).strftime('%Y-%m-%d')
        if file_date == yesterday:
            infos = process_messages(file_path)
            all_key_infos.extend(infos)
    except Exception as e:
        print(f"Error processing {file_path}: {e}")

# 写入结构化记忆文档
memory_dir = "/root/.openclaw/workspace/memory"
output_file = f"{memory_dir}/{yesterday}.md"
with open(output_file, 'w', encoding='utf-8') as f:
    f.write(f'# 每日关键信息摘要 - {yesterday}\n\n')
    f.write(f'**提取时间**: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}\n\n')
    f.write(f'**关键信息条数**: {len(all_key_infos)}\n\n')
    f.write('---\n\n')
    
    # 按类别汇总
    categories = defaultdict(list)
    for item in all_key_infos:
        for cat, contents in item['info'].items():
            if contents:
                categories[cat].extend(contents)
    
    # 去重
    for cat in categories:
        categories[cat] = list(set(categories[cat]))[:10]  # 每类最多10条
    
    # 写入各类别
    cat_names = {
        'decisions': '重要决策',
        'rules': '规则更新',
        'configs': '配置变更',
        'tasks': '任务更新',
        'data_updates': '数据更新',
        'issues': '问题修复',
        'others': '其他信息'
    }
    
    for cat, name in cat_names.items():
        if categories.get(cat):
            f.write(f'## {name}\n\n')
            for i, content in enumerate(categories[cat], 1):
                f.write(f'{i}. {content}\n\n')
            f.write('---\n\n')

print(f"已提取 {len(all_key_infos)} 条关键信息到 {output_file}")
EOF

RESULT=$?
if [ $RESULT -eq 0 ]; then
    echo "✅ 关键信息提取完成" >> "$LOG_FILE"
else
    echo "❌ 提取失败，退出码: $RESULT" >> "$LOG_FILE"
fi

echo "结束时间：$(date '+%Y-%m-%d %H:%M:%S')" >> "$LOG_FILE"
echo "==========================================" >> "$LOG_FILE"
echo "" >> "$LOG_FILE"

exit $RESULT
