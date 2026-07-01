#!/usr/bin/env python3
"""
GERD智能日报自动化推送脚本 - 最终修正版
修复了数据读取问题
"""

import requests
import json
from datetime import datetime
import re

# 企业微信应用配置
CORP_ID = "ww08599edfddb8a7f7"
CORP_SECRET = "9JC0zgRmhlZdtLR3cotpfilHEKTOeJ-mliH-SC-nlo8"
DOC_ID = "dcDtYGNt5oVeRZ4iKiKejUmDisLxAqWlJy8IJw4H_sG7fohtT6wIFlI5oJ59SQ1h8XHkrJyk4IwavyrDZuQ7tfng"

# 推送地址（测试）
TEST_WEBHOOK_URL = "https://qyapi.weixin.qq.com/cgi-bin/webhook/send?key=73f79b86-65cc-4fb4-9ad6-9fb78e56bed2"
FORMAL_WEBHOOK_URL = "https://qyapi.weixin.qq.com/cgi-bin/webhook/send?key=d48b52de-b313-4304-b470-514721427ac7"
WEBHOOK_URL = TEST_WEBHOOK_URL  # 当前使用测试地址

def get_access_token():
    """获取access_token"""
    url = f"https://qyapi.weixin.qq.com/cgi-bin/gettoken?corpid={CORP_ID}&corpsecret={CORP_SECRET}"
    resp = requests.get(url, timeout=10).json()
    return resp.get('access_token', '')

def read_required_reporters(token):
    """读取需汇报人员名单"""
    url = f"https://qyapi.weixin.qq.com/cgi-bin/wedoc/smartsheet/get_records?access_token={token}"
    
    # 使用json字符串发送，而不是json参数
    data_json = json.dumps({
        "docid": DOC_ID,
        "sheet_id": "tYwHC8",
        "limit": 100
    })
    
    response = requests.post(url, data=data_json, timeout=30)
    result = response.json()
    
    if result.get('errcode') != 0:
        print(f"读取需汇报人员失败: {result}")
        return []
    
    reporters = []
    for record in result.get('records', []):
        values = record.get('values', {})
        if '需汇报人员' in values and values['需汇报人员']:
            user_id = values['需汇报人员'][0].get('user_id', '')
            if user_id:
                reporters.append(user_id)
    
    return reporters

def read_gerd_daily(token):
    """读取GERD智能日报内容"""
    url = f"https://qyapi.weixin.qq.com/cgi-bin/wedoc/smartsheet/get_records?access_token={token}"
    
    today = datetime.now().strftime("%Y年%m月%d日")
    
    # 使用json字符串发送
    data_json = json.dumps({
        "docid": DOC_ID,
        "sheet_id": "q979lj",
        "limit": 100
    })
    
    response = requests.post(url, data=data_json, timeout=30)
    result = response.json()
    
    if result.get('errcode') != 0:
        print(f"读取失败: {result}")
        return [], set()
    
    records = []
    submitted_users = set()
    
    for record in result.get('records', []):
        values = record.get('values', {})
        
        create_time = values.get('创建时间', '')
        
        # 只获取今天的记录
        if today in str(create_time):
            creator = ""
            if '创建人' in values and values['创建人']:
                creator = values['创建人'][0].get('user_id', '')
            
            summary = values.get('今日总结', [{}])[0].get('text', '') if values.get('今日总结') else ''
            chat1 = values.get('今日面聊1', [{}])[0].get('text', '') if values.get('今日面聊1') else ''
            chat2 = values.get('今日面聊2', [{}])[0].get('text', '') if values.get('今日面聊2') else ''
            remark = values.get('备注', [{}])[0].get('text', '') if values.get('备注') else ''
            
            records.append({
                'summary': summary,
                'chat1': chat1,
                'chat2': chat2,
                'remark': remark,
                'create_time': create_time
            })
            
            if creator:
                submitted_users.add(creator)
    
    return records, submitted_users

def get_user_name(user_id):
    """获取用户姓名"""
    name_map = {
        'ranqirong': '冉启荣',
        'wangdongmei': '王冬梅',
        'mozhangjun': '莫长君',
        'YuYuYan01': '于羽燕',
        'luojing': '罗婧',
        'LiZhiNeng': '李治能',
        '18177148507': '邓蓉',
        'haolibo': '郝立波'
    }
    return name_map.get(user_id, user_id)

def extract_key_points(text):
    """提取关键事项"""
    key_points = []
    sentences = re.split(r'[。；;\n]', text)
    
    for sent in sentences:
        sent = sent.strip()
        if len(sent) < 5:
            continue
        
        if any(kw in sent for kw in ['完成', '上线', '交付', '发布', '部署', '通过']):
            key_points.append(('成果', sent))
        elif any(kw in sent for kw in ['问题', '风险', '延期', '失败', 'bug', '错误', '异常']):
            key_points.append(('问题', sent))
        elif any(kw in sent for kw in ['计划', '安排', '准备', '预计', '明天', '下周', '待办']):
            key_points.append(('待办', sent))
        elif any(kw in sent for kw in ['沟通', '确认', '会议', '讨论', '评审', '对齐']):
            key_points.append(('沟通', sent))
    
    return key_points

def summarize_content(records):
    """智能总结内容"""
    categories = {
        '今日成果': [],
        '今日问题': [],
        '下一步待办': [],
        '其他': []
    }
    
    for record in records:
        all_content = record['summary']
        if record['chat1']:
            all_content += "；" + record['chat1']
        if record['chat2']:
            all_content += "；" + record['chat2']
        if record['remark']:
            all_content += "；" + record['remark']
        
        key_points = extract_key_points(all_content)
        
        for point_type, point_content in key_points:
            if point_type == '成果':
                categories['今日成果'].append(point_content)
            elif point_type == '问题':
                categories['今日问题'].append(point_content)
            elif point_type == '待办':
                categories['下一步待办'].append(point_content)
            else:
                categories['其他'].append(point_content)
    
    for cat in categories:
        categories[cat] = list(set(categories[cat]))
        categories[cat] = categories[cat][:10]
    
    return categories

def format_summary_item(content):
    """格式化总结项"""
    content = content.strip()
    
    if len(content) > 50:
        match = re.search(r'(完成|上线|发布|交付|部署|通过|解决|优化|新增).*?([\u4e00-\u9fa5]+(?:功能|系统|模块|看板|报表|流程|接口|页面|文档))', content)
        if match:
            return match.group(0)
    
    return content

def format_message(categories, not_reported_users):
    """格式化推送消息"""
    today = datetime.now().strftime("%Y年%m月%d日")
    
    content = f"📋 **GERD智能日报 - {today}**\n\n"
    content += "---\n\n"
    
    # 第一项：今日未汇报人员
    content += "## 👤 今日未汇报人员\n\n"
    if not_reported_users:
        user_names = [get_user_name(uid) for uid in not_reported_users]
        content += ", ".join(user_names)
        content += f"（共{len(not_reported_users)}人）\n\n"
    else:
        content += "无（所有人都已提交日报）\n\n"
    
    # 今日成果
    content += "## ✅ 今日成果\n\n"
    if categories['今日成果']:
        for i, item in enumerate(categories['今日成果'], 1):
            formatted = format_summary_item(item)
            content += f"{i}. {formatted}\n\n"
    else:
        content += "无\n\n"
    
    # 今日问题
    content += "## ⚠️ 今日问题\n\n"
    if categories['今日问题']:
        for i, item in enumerate(categories['今日问题'], 1):
            formatted = format_summary_item(item)
            content += f"{i}. {formatted}\n\n"
    else:
        content += "无\n\n"
    
    # 下一步待办
    content += "## 📌 下一步待办\n\n"
    if categories['下一步待办']:
        for i, item in enumerate(categories['下一步待办'], 1):
            formatted = format_summary_item(item)
            content += f"{i}. {formatted}\n\n"
    else:
        content += "无\n\n"
    
    # 其他
    content += "## 📝 其他\n\n"
    if categories['其他']:
        for i, item in enumerate(categories['其他'], 1):
            formatted = format_summary_item(item)
            content += f"{i}. {formatted}\n\n"
    else:
        content += "无\n\n"
    
    content += "---\n"
    content += "💡 此消息由GERD智能日报系统自动推送\n"
    
    return content

def send_webhook(message):
    """发送企业微信机器人消息"""
    headers = {"Content-Type": "application/json"}
    data = {
        "msg