#!/usr/bin/env python3
import requests
import json
from datetime import datetime

token = "y9N95_fhKKl-CM7LXZvbEy0QAh74YZdFx38bC4hFAMnqsQRkInN1kG0tj37B2Vv4fBgNTRV0Xj68qK7gU83dVU-6glLJTF-vziVmkoQSSlWQ6jt0L_XcoMinVjN7FXrIi__QkTqFg9sxVIeuAuxSWHzTOSJ0TCuObcydj_ss18-1hCa6YbQoK6IZIEwipwW2wrrx24JDvUqEDelevAxgbA"
DOC_ID = "dcDtYGNt5oVeRZ4iKiKejUmDisLxAqWlJy8IJw4H_sG7fohtT6wIFlI5oJ59SQ1h8XHkrJyk4IwavyrDZuQ7tfng"

print("=== GERD日报数据读取测试 ===\n")

# 1. 读取需汇报人员名单
print("1. 读取需汇报人员名单...")
url1 = f"https://qyapi.weixin.qq.com/cgi-bin/wedoc/smartsheet/get_records?access_token={token}"
resp1 = requests.post(url1, data=json.dumps({"docid": DOC_ID, "sheet_id": "tYwHC8", "limit": 100}), timeout=30).json()

required_reporters = []
for record in resp1.get('records', []):
    values = record.get('values', {})
    if '需汇报人员' in values and values['需汇报人员']:
        user_id = values['需汇报人员'][0].get('user_id', '')
        if user_id:
            required_reporters.append(user_id)

print(f"   需汇报人员: {required_reporters}")
print(f"   共 {len(required_reporters)} 人\n")

# 2. 读取今日已提交人员
print("2. 读取今日已提交人员...")
today = datetime.now().strftime("%Y年%m月%d日")
url2 = f"https://qyapi.weixin.qq.com/cgi-bin/wedoc/smartsheet/get_records?access_token={token}"
resp2 = requests.post(url2, data=json.dumps({"docid": DOC_ID, "sheet_id": "q979lj", "limit": 100}), timeout=30).json()

submitted_users = set()
for record in resp2.get('records', []):
    values = record.get('values', {})
    create_time = values.get('创建时间', '')
    
    if today in str(create_time):
        creator = ""
        if '创建人' in values and values['创建人']:
            creator = values['创建人'][0].get('user_id', '')
        if creator:
            submitted_users.add(creator)

print(f"   今日已提交: {submitted_users}")
print(f"   共 {len(submitted_users)} 人\n")

# 3. 计算未汇报人员
print("3. 计算未汇报人员...")
not_reported = set(required_reporters) - submitted_users

name_map = {
    'ranqirong': '冉启荣', 'wangdongmei': '王冬梅', 'mozhangjun': '莫长君',
    'YuYuYan01': '于羽燕', 'luojing': '罗婧', 'LiZhiNeng': '李治能',
    '18177148507': '邓蓉', 'haolibo': '郝立波'
}

print(f"   未汇报人员: {not_reported}")
print(f"   共 {len(not_reported)} 人")
print(f"   中文名: {[name_map.get(u, u) for u in not_reported]}")
