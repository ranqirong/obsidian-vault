#!/bin/bash
# 任务：每日关键信息提取
# 执行时间：每天 01:00
# 功能：提取前一天（00:00归档的）记忆文档中的关键信息，写入长期记忆 MEMORY.md

set -e

WORK_DIR="/root/.openclaw/workspace"
MEMORY_DIR="$WORK_DIR/memory"
SCRIPT_DIR="$WORK_DIR/automation-tasks"
LOG_FILE="$SCRIPT_DIR/logs/memory_extract.log"

# 获取昨天日期
YESTERDAY=$(date -d "yesterday" +%Y-%m-%d)
YESTERDAY_FILE="$MEMORY_DIR/$YESTERDAY.md"

echo "==========================================" >> "$LOG_FILE"
echo "任务：每日关键信息提取" >> "$LOG_FILE"
echo "执行时间：$(date '+%Y-%m-%d %H:%M:%S')" >> "$LOG_FILE"
echo "处理日期：$YESTERDAY" >> "$LOG_FILE"
echo "==========================================" >> "$LOG_FILE"

# 创建日志目录
mkdir -p "$SCRIPT_DIR/logs"

# 检查昨天的记忆文件是否存在
if [ ! -f "$YESTERDAY_FILE" ]; then
    echo "⚠️ 昨天的记忆文件不存在: $YESTERDAY_FILE" >> "$LOG_FILE"
    echo "跳过本次执行" >> "$LOG_FILE"
    exit 0
fi

# 创建 Python 脚本进行关键信息提取
python3 << EOF
import re
import os
from datetime import datetime

def extract_key_info(content):
    """从聊天记录中提取关键信息"""
    key_info = []
    
    lines = content.split('\\n')
    current_section = None
    
    for line in lines:
        line = line.strip()
        if not line:
            continue
            
        # 提取用户明确要求的规则
        if re.search(r'(规则|要求|记住|记录|写入|添加).*', line, re.IGNORECASE):
            # 获取上下文（前后几行）
            key_info.append({
                'type': 'rule',
                'content': line,
                'importance': 'high'
            })
        
        # 提取配置信息
        if re.search(r'(配置|密钥|secret|token|密码|账号|id).*', line, re.IGNORECASE):
            key_info.append({
                'type': 'config',
                'content': line,
                'importance': 'high'
            })
        
        # 提取重要决策
        if re.search(r'(决定|确认|确定|采用|选择).*', line, re.IGNORECASE):
            key_info.append({
                'type': 'decision',
                'content': line,
                'importance': 'medium'
            })
        
        # 提取偏好设置
        if re.search(r'(偏好|喜欢|习惯|总是|从不|每次).*', line, re.IGNORECASE):
            key_info.append({
                'type': 'preference',
                'content': line,
                'importance': 'medium'
            })
    
    return key_info

def update_memory_md(date_str, key_info_list):
    """更新 MEMORY.md 文件"""
    memory_file = "$WORK_DIR/MEMORY.md"
    
    # 读取现有内容
    existing_content = ""
    if os.path.exists(memory_file):
        with open(memory_file, 'r', encoding='utf-8') as f:
            existing_content = f.read()
    
    # 准备新内容
    new_section = f"\\n## 每日记忆摘要 - {date_str}\\n\\n"
    new_section += f"**提取时间**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\\n\\n"
    
    if not key_info_list:
        new_section += "*当天没有提取到关键信息*\\n\\n"
    else:
        # 按类型分组
        by_type = {}
        for info in key_info_list:
            t = info['type']
            if t not in by_type:
                by_type[t] = []
            by_type[t].append(info)
        
        # 生成内容
        type_names = {
            'rule': '规则与要求',
            'config': '配置信息',
            'decision': '重要决策',
            'preference': '用户偏好'
        }
        
        for t in ['rule', 'config', 'decision', 'preference']:
            if t in by_type:
                new_section += f"### {type_names.get(t, t)}\\n\\n"
                for i, info in enumerate(by_type[t][:10], 1):  # 限制数量
                    content = info['content'].replace('\\n', ' ')
                    if len(content) > 300:
                        content = content[:300] + '...'
                    new_section += f"{i}. {content}\\n"
                new_section += "\\n"
    
    new_section += "---\\n"
    
    # 插入到 "## 其他记忆" 之前
    if "## 其他记忆" in existing_content:
        updated_content = existing_content.replace(
            "## 其他记忆",
            new_section + "\\n## 其他记忆"
        )
    else:
        updated_content = existing_content + "\\n" + new_section
    
    # 写入文件
    with open(memory_file, 'w', encoding='utf-8') as f:
        f.write(updated_content)
    
    return len(key_info_list)

# 读取昨天的记忆文件
with open("$YESTERDAY_FILE", 'r', encoding='utf-8') as f:
    content = f.read()

# 提取关键信息
key_info = extract_key_info(content)

# 更新 MEMORY.md
count = update_memory_md("$YESTERDAY", key_info)

print(f"从 $YESTERDAY 提取了 {count} 条关键信息")
print(f"已更新 $WORK_DIR/MEMORY.md")
EOF

RESULT=$?
if [ $RESULT -eq 0 ]; then
    echo "✅ 关键信息提取完成" >> "$LOG_FILE"
else
    echo "❌ 关键信息提取失败，退出码: $RESULT" >> "$LOG_FILE"
fi

echo "结束时间：$(date '+%Y-%m-%d %H:%M:%S')" >> "$LOG_FILE"
echo "==========================================" >> "$LOG_FILE"
echo "" >> "$LOG_FILE"

exit $RESULT
