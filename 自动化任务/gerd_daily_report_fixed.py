#!/usr/bin/env python3
"""
GERD智能日报自动化推送脚本 - 完整修正版
使用field_id读取数据，推送至测试地址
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
    """读取需汇报人员名单 - 使用field_id"""
    url = f"https://qyapi.weixin.qq.com/cgi-bin/wedoc/smartsheet/get_records?access_token={token}"
    headers = {"Content-Type": "application/json"}
    
    data = {
        "docid": DOC_ID,
        "sheet_id": "tYwHC8",
        "key_type": "CELL_VALUE_KEY_TYPE_FIELD_ID",
        "limit": 100
    }
    
    response = requests.post(url, headers=headers, json=data, timeout=30)
    result = response.json()
    
    if result.get('errcode') != 0:
        print(f"读取需汇报人员失败: {result}")
        return []
    
    reporters = []
    for record in result.get('records', []):
        values = record.get('values', {})
        # field_id: fxbN7t = 需汇报人员
        if 'fxbN7t' in values and values['fxbN7t']:
            user_id = values['fxbN7t'][0].get('user_id', '')
            if user_id:
                reporters.append(user_id)
    
    return reporters

def read_gerd_daily(token):
    """读取GERD智能日报内容 - 使用field_id"""
    url = f"https://qyapi.weixin.qq.com/cgi-bin/wedoc/smartsheet/get_records?access_token={token}"
    headers = {"Content-Type": "application/json"}
    
    today = datetime.now().strftime("%Y年%m月%d日")
    
    data = {
        "docid": DOC_ID,
        "sheet_id": "q979lj",
        "key_type": "CELL_VALUE_KEY_TYPE_FIELD_ID",
        "limit": 100
    }
    
    response = requests.post(url, headers=headers, json=data, timeout=30)
    result = response.json()
    
    if result.get('errcode') != 0:
        print(f"读取失败: {result}")
        return [], set()
    
    records = []
    submitted_users = set()
    
    for record in result.get('records', []):
        values = record.get('values', {})
        
        # 使用field_id读取字段
        # fOsHiJ = 今日总结, fuMKb7 = 今日面聊1, fI6Yun = 今日面聊2, f4Vl3S = 备注
        # f7Mbzg = 创建人, ft50bH = 创建时间
        summary = ""
        if 'fOsHiJ' in values and values['fOsHiJ']:
            summary = values['fOsHiJ'][0].get('text', '')
        
        chat1 = ""
        if 'fuMKb7' in values and values['fuMKb7']:
            chat1 = values['fuMKb7'][0].get('text', '')
        
        chat2 = ""
        if 'fI6Yun' in values and values['fI6Yun']:
            chat2 = values['fI6Yun'][0].get('text', '')
        
        remark = ""
        if 'f4Vl3S' in values and values['f4Vl3S']:
            remark = values['f4Vl3S'][0].get('text', '')
        
        creator = ""
        if 'f7Mbzg' in values and values['f7Mbzg']:
            creator = values['f7Mbzg'][0].get('user_id', '')
        
        create_time = values.get('ft50bH', '')
        
        # 只获取今天的记录
        if today in str(create_time) or summary or chat1 or chat2:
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
        "msgtype": "markdown",
        "markdown": {
            "content": message
        }
    }
    
    response = requests.post(WEBHOOK_URL, headers=headers, json=data, timeout=10)
    result = response.json()
    
    if result.get('errcode') == 0:
        print("✅ 推送成功")
        return True
    else:
        print(f"❌ 推送失败: {result}")
        return False

def main():
    """主函数"""
    print("=" * 60)
    print("GERD智能日报自动化推送")
    print(f"运行时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"推送地址: 测试地址")
    print("=" * 60)
    print()
    
    # 获取token
    token = get_access_token()
    print("✅ Access Token获取成功")
    
    # 读取需汇报人员名单
    required_reporters = read_required_reporters(token)
    print(f"✅ 读取到 {len(required_reporters)} 位需汇报人员")
    if required_reporters:
        print(f"   名单: {', '.join([get_user_name(u) for u in required_reporters])}")
    
    # 读取GERD日报内容
    records, submitted_users = read_gerd_daily(token)
    print(f"✅ 读取到 {len(records)} 条今日记录")
    print(f"✅ 已提交人员: {len(submitted_users)} 人")
    if submitted_users:
        print(f"   {', '.join([get_user_name(u) for u in submitted_users])}")
    print()
    
    # 计算未汇报人员
    not_reported_users = set(required_reporters) - submitted_users
    print(f"📊 未汇报人员: {len(not_reported_users)} 人")
    if not_reported_users:
        print(f"   {', '.join([get_user_name(u) for u in not_reported_users])}")
    print()
    
    # 智能总结内容
    categories = summarize_content(records)
    
    print("📊 内容分类统计:")
    for cat, items in categories.items():
        print(f"  {cat}: {len(items)} 条")
    print()
    
    # 格式化消息
    message = format_message(categories, not_reported_users)
    
    # 推送到测试地址
    print("🚀 正在推送日报到测试地址...")
    success = send_webhook(message)
    
    if success:
        print("\n✅ 日报推送成功！（测试地址）")
        print("请确认格式无误后，再切换到正式地址")
    else:
        print("\n❌ 日报推送失败")

if __name__ == "__main__":
    main()
