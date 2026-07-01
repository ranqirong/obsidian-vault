#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
提取历史聊天记录并按天整理
"""

import json
import os
import glob
from datetime import datetime
from collections import defaultdict

def extract_messages_from_jsonl(file_path):
    """从 jsonl 文件中提取用户和助手消息"""
    messages = []
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            for line in f:
                try:
                    data = json.loads(line.strip())
                    if data.get('type') == 'message':
                        msg = data.get('message', {})
                        role = msg.get('role')
                        timestamp = data.get('timestamp', '')
                        
                        if role in ['user', 'assistant']:
                            content = msg.get('content', [])
                            text_content = ""
                            for item in content:
                                if isinstance(item, dict) and item.get('type') == 'text':
                                    text_content += item.get('text', '')
                            
                            if text_content and not text_content.startswith('[cron:') and not text_content.startswith('[Inter-session'):
                                messages.append({
                                    'role': role,
                                    'timestamp': timestamp,
                                    'content': text_content[:500]  # 限制长度
                                })
                except json.JSONDecodeError:
                    continue
    except Exception as e:
        print(f"Error reading {file_path}: {e}")
    
    return messages

def main():
    # 获取所有会话文件
    session_files = glob.glob('/root/.openclaw/agents/main/sessions/*.jsonl')
    
    # 按日期分组的消息
    daily_messages = defaultdict(list)
    
    for file_path in session_files:
        # 从文件名提取日期
        filename = os.path.basename(file_path)
        # 尝试从文件修改时间获取日期
        try:
            mtime = os.path.getmtime(file_path)
            date_str = datetime.fromtimestamp(mtime).strftime('%Y-%m-%d')
        except:
            date_str = 'unknown'
        
        messages = extract_messages_from_jsonl(file_path)
        for msg in messages:
            # 从时间戳提取日期
            try:
                if msg['timestamp']:
                    ts = msg['timestamp']
                    if isinstance(ts, str):
                        date = ts.split('T')[0]
                    else:
                        # 假设是毫秒时间戳
                        date = datetime.fromtimestamp(ts/1000).strftime('%Y-%m-%d')
                else:
                    date = date_str
            except:
                date = date_str
            
            daily_messages[date].append(msg)
    
    # 按日期排序
    sorted_dates = sorted(daily_messages.keys())
    
    # 输出统计
    print(f"找到 {len(sorted_dates)} 天的聊天记录")
    for date in sorted_dates:
        print(f"  {date}: {len(daily_messages[date])} 条消息")
    
    # 保存到文件
    output_dir = '/root/.openclaw/workspace/memory'
    os.makedirs(output_dir, exist_ok=True)
    
    for date in sorted_dates:
        output_file = os.path.join(output_dir, f'{date}.md')
        with open(output_file, 'w', encoding='utf-8') as f:
            f.write(f'# 聊天记录 - {date}\n\n')
            
            msgs = daily_messages[date]
            # 按时间排序
            msgs.sort(key=lambda x: x['timestamp'] if x['timestamp'] else '')
            
            for msg in msgs:
                role = '**用户**' if msg['role'] == 'user' else '**助手**'
                content = msg['content'].replace('\n', ' ')
                f.write(f'{role}: {content}\n\n')
        
        print(f"已保存: {output_file}")

if __name__ == '__main__':
    main()
