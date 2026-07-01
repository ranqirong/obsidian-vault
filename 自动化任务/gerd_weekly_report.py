#!/usr/bin/env python3
"""
GERD智能周报自动化推送脚本 v1.0
基于GERD智能日报1.0数据，聚合本周（周一至周日）的汇报情况
"""

import requests
import json
from datetime import datetime, timedelta
import re

# 企业微信应用配置
CORP_ID = "ww08599edfddb8a7f7"
CORP_SECRET = "9JC0zgRmhlZdtLR3cotpfilHEKTOeJ-mliH-SC-nlo8"
DOC_ID = "dcDtYGNt5oVeRZ4iKiKejUmDisLxAqWlJy8IJw4H_sG7fohtT6wIFlI5oJ59SQ1h8XHkrJyk4IwavyrDZuQ7tfng"

# 推送地址
TEST_WEBHOOK_URL = "https://qyapi.weixin.qq.com/cgi-bin/webhook/send?key=73f79b86-65cc-4fb4-9ad6-9fb78e56bed2"
FORMAL_WEBHOOK_URL = "https://qyapi.weixin.qq.com/cgi-bin/webhook/send?key=d48b52de-b313-4304-b470-514721427ac7"
WEBHOOK_URL = FORMAL_WEBHOOK_URL

# ============================================================
# API 调用
# ============================================================

def get_access_token():
    url = f"https://qyapi.weixin.qq.com/cgi-bin/gettoken?corpid={CORP_ID}&corpsecret={CORP_SECRET}"
    resp = requests.get(url, timeout=30).json()
    return resp.get('access_token', '')

def get_user_mapping(token):
    url = f"https://qyapi.weixin.qq.com/cgi-bin/user/list?access_token={token}&department_id=1&fetch_child=1"
    resp = requests.get(url, timeout=30).json()
    user_id_to_name = {}
    name_to_user_id = {}
    for user in resp.get('userlist', []):
        uid = user.get('userid', '')
        name = user.get('name', '')
        if uid and name:
            user_id_to_name[uid] = name
            name_to_user_id[name] = uid
    return user_id_to_name, name_to_user_id

def read_required_reporters(token):
    url = f"https://qyapi.weixin.qq.com/cgi-bin/wedoc/smartsheet/get_records?access_token={token}"
    headers = {"Content-Type": "application/json"}
    data = {
        "docid": DOC_ID,
        "sheet_id": "tYwHC8",
        "key_type": "CELL_VALUE_KEY_TYPE_FIELD_ID",
        "limit": 100
    }
    response = requests.post(url, headers=headers, data=json.dumps(data), timeout=60)
    result = response.json()
    if result.get('errcode') != 0:
        print(f"读取需汇报人员失败: {result}")
        return []
    reporters = []
    for record in result.get('records', []):
        values = record.get('values', {})
        if 'fxbN7t' in values and values['fxbN7t']:
            user_id = values['fxbN7t'][0].get('user_id', '')
            if user_id:
                reporters.append(user_id)
    return reporters

def read_all_records(token):
    """分页读取智能表格全部记录"""
    url = f"https://qyapi.weixin.qq.com/cgi-bin/wedoc/smartsheet/get_records?access_token={token}"
    headers = {"Content-Type": "application/json"}
    all_records = []
    offset = 0
    limit = 100
    while True:
        data = {"docid": DOC_ID, "sheet_id": "q979lj", "limit": limit, "offset": offset}
        response = requests.post(url, headers=headers, data=json.dumps(data), timeout=60)
        result = response.json()
        if result.get('errcode') != 0:
            print(f"读取日报失败: {result}")
            return all_records
        records = result.get('records', [])
        all_records.extend(records)
        if len(records) < limit:
            break
        offset += limit
    return all_records

def get_week_range():
    """获取上周完整周范围（上周一至上周日）"""
    now = datetime.now()
    # 本周一
    this_monday = now - timedelta(days=now.weekday())
    # 上周一
    last_monday = this_monday - timedelta(days=7)
    # 上周日
    last_sunday = this_monday - timedelta(days=1)
    week_start = datetime(last_monday.year, last_monday.month, last_monday.day, 0, 0, 0)
    week_end = datetime(last_sunday.year, last_sunday.month, last_sunday.day, 23, 59, 59)
    return week_start, week_end

# ============================================================
# 内容分类
# ============================================================

AI_WRAP_PATTERNS = [
    '·今日工作', '更新要点', '完整总结',
    '根据您今天', '以下是今日', '以下是今日工作总结',
    '今日工作总结及明日工作', '明日工作计划', '明日工作计划：', '今日工作总结',
    '明日工作计',
]

def extract_key_items(text):
    if not text:
        return []
    items = []
    seen = set()
    for line in text.split('\n'):
        line = line.strip()
        if not line:
            continue
        skip = False
        for pattern in AI_WRAP_PATTERNS:
            if pattern in line:
                skip = True
                break
        if skip:
            continue
        if line.startswith('好的，') and '根据您今天' in line:
            continue
        cleaned = re.sub(r'^\d+[、.\.）)\s]+', '', line)
        cleaned = re.sub(r'^[-•·]\s*', '', cleaned)
        if cleaned.startswith('●'):
            cleaned = re.sub(r'^●\s*', '', cleaned)
            if not cleaned:
                continue
        if cleaned in seen:
            continue
        if len(cleaned) < 8:
            continue
        seen.add(cleaned)
        items.append(cleaned)
    return items

def classify_item(text):
    skip_kw = ['根据通知', '收到通知', '收到集团', '根据新版']
    for kw in skip_kw:
        if text.startswith(kw):
            return None
    if text.startswith('基于') and ('您的资料' in text or '您的工作' in text):
        return None

    pending_kw = ['未解决', '未完全', '未修复', '未成功', '还未', '尚未',
                  '卡点', '尝试中', '搭建中', '推进中', '进行中',
                  '等待', '后续', '暂停', '准备后续', '等待后续',
                  '待修复', '待解决', '待完成', '待确认', '待上线',
                  '待开发', '准备', '只做了一些尝试']
    for kw in pending_kw:
        if kw in text:
            return 'pending'

    problem_kw = ['错误', '异常', '失败', 'bug', '报错', '崩溃', '阻塞',
                  '出现问题', '遇到问题']
    for kw in problem_kw:
        if kw in text:
            return 'problem'

    achievement_kw = ['完成', '实现', '修复', '搭建', '建立', '创建', '制作',
                     '开通', '成功', '导出', '生成', '增加', '转移', '规范',
                     '验证通过', '接入', '上线', '提交', '优化', '改进',
                     '开发', '交付', '发布', '部署', '配置', '设置',
                     '已完成', '已实现', '已修复', '已建立', '精简',
                     '参加', '确认', '沟通', '指导', '推动', '宣导',
                     '跟踪', '起草', '编辑', '纠正', '审核', '明确',
                     '输出', '反馈', '切换', '处理', '申请', '讨论']
    for kw in achievement_kw:
        if kw in text:
            return 'achievement'
    return 'other'

DOMAIN_KEYWORDS = {
    '📊 数据自动化': ['数据', '看板', '自动化', '导出', '报表', 'Uclaw', 'UClaw', 'U+', 'MCP', '绑定', 'dashboard', 'SQL', 'ETL', '数据链', '系统', '接口', '同步', '付费', '入职', '回调'],
    '📋 日报体系': ['日报', '智能总结', '面聊', '模板', '通报', '填写', '规范', '考核', 'GERD', '汇报', '知识库', '机器人'],
    '📝 行政制度': ['岗位说明书', 'SOP', '通知', '制度', '薪酬', '提成', '奖金', '效率改革', '月初', '财务', '人事', '档案', '考勤', '提成方案', '薪酬规则', '应用号配置', '解约', '收费', '发文', '会员费'],
    '📑 智能表格': ['智能表格', '审批流', '创建规则', '权限', 'smartsheet'],
    '📅 工作计划': ['计划', '会议', '述职', '纪要', '跟表', '共创会'],
}

def classify_domain(text):
    for domain, kws in DOMAIN_KEYWORDS.items():
        if any(kw in text for kw in kws):
            return domain
    return '💼 其他业务'

def truncate(text, max_len=80):
    if len(text) > max_len:
        return text[:max_len] + '…'
    return text

# ============================================================
# 构建周报
# ============================================================

def build_weekly_report(required_user_ids, week_records, name_to_user_id, user_id_to_name, week_start, week_end):
    """构建周报推送内容"""
    now = datetime.now()
    week_range = f"{week_start.strftime('%m月%d日')} ~ {week_end.strftime('%m月%d日')}"

    # 上周的完整7天
    total_days = 7
    required_total = len(required_user_ids)

    # 按天统计汇报情况（上周7天）
    daily_stats = {}
    for d in range(total_days):
        day = week_start + timedelta(days=d)
        day_str = day.strftime('%Y-%m-%d')
        weekday_map = {0: '周一', 1: '周二', 2: '周三', 3: '周四', 4: '周五', 5: '周六', 6: '周日'}
        weekday = weekday_map.get(day.weekday(), '')
        day_records = [r for r in week_records if r['date'] == day_str]
        submitted_names = set()
        for rec in day_records:
            uid = name_to_user_id.get(rec['creator_name'], '')
            if uid:
                submitted_names.add(uid)
        not_submitted = [user_id_to_name.get(uid, uid) for uid in required_user_ids if uid not in submitted_names]
        daily_stats[day_str] = {
            'weekday': weekday,
            'submitted': len(submitted_names),
            'not_submitted': not_submitted,
            'records': day_records,
        }

    # 整体统计
    total_records = len(week_records)
    all_submitters = set()
    all_achievements = 0
    all_pending = []
    domain_results = {}
    daily_achievements = {}  # date -> count
    daily_achievements_detail = {}  # date -> [(domain, item)]

    for rec in week_records:
        name = rec['creator_name']
        uid = name_to_user_id.get(name, '')
        if uid:
            all_submitters.add(uid)
        date = rec['date']
        items = extract_key_items(rec['summary'])
        date_ach_count = 0
        date_ach_detail = []
        for item in items:
            cat = classify_item(item)
            if cat is None:
                continue
            if cat in ('pending', 'problem'):
                all_pending.append((name, date, truncate(item, 80)))
            elif cat == 'achievement':
                all_achievements += 1
                date_ach_count += 1
                domain = classify_domain(item)
                if domain not in domain_results:
                    domain_results[domain] = {'people': set(), 'items': [], 'count': 0}
                domain_results[domain]['people'].add(name)
                domain_results[domain]['count'] += 1
                domain_results[domain]['items'].append((name, item))
                date_ach_detail.append((domain, name, item))
        daily_achievements[date] = date_ach_count
        daily_achievements_detail[date] = date_ach_detail

    # 汇报率
    submit_rate = len(all_submitters) / required_total * 100 if required_total > 0 else 0

    # 构建报告
    lines = []

    # Header
    lines.append(f"<font color=\"info\">📊 GERD智能周报 · {week_range}</font>")
    lines.append(f"")

    # 本周概览
    lines.append(f"<font color=\"info\">▎本周概览</font>")
    lines.append(f"")
    lines.append(f"· 汇报期：{total_days}天（周一至{now.strftime('%A的中文' if hasattr(now.strftime, '__call__') else '今天')})")
    weekday_map = {0: '周一', 1: '周二', 2: '周三', 3: '周四', 4: '周五', 5: '周六', 6: '周日'}
    lines.append(f"· 汇报期：{total_days}天（周一至{weekday_map.get(now.weekday(), '今天')}）")
    lines.append(f"· 总记录数：**{total_records}** 条")
    lines.append(f"· 参与人数：{len(all_submitters)}人 / 应汇报 {required_total}人")
    lines.append(f"· 汇报率：**{submit_rate:.0f}%**")
    lines.append(f"· 成果总数：**{all_achievements}** 项")
    lines.append(f"")

    # 每日汇报情况
    lines.append(f"<font color=\"info\">▎每日汇报情况</font>")
    lines.append(f"")
    for day_str, stats in sorted(daily_stats.items()):
        day_label = f"{day_str}（{stats['weekday']}）"
        if stats['not_submitted']:
            ns = '、'.join(stats['not_submitted'])
            lines.append(f"· {day_label}：{stats['submitted']}/{required_total}人 未提交：{ns}")
        else:
            lines.append(f"· {day_label}：{stats['submitted']}/{required_total}人 ✅ 全员")
        ach_count = daily_achievements.get(day_str, 0)
        if ach_count > 0:
            lines.append(f"  成果 {ach_count}项")
    lines.append(f"")

    # 人员汇报统计
    lines.append(f"<font color=\"info\">▎人员汇报统计</font>")
    lines.append(f"")
    person_stats = {}
    for rec in week_records:
        name = rec['creator_name']
        if name not in person_stats:
            person_stats[name] = {'days': set(), 'items': 0}
        person_stats[name]['days'].add(rec['date'])
        items = extract_key_items(rec['summary'])
        for item in items:
            if classify_item(item) == 'achievement':
                person_stats[name]['items'] += 1

    # 按成果数排序
    sorted_people = sorted(person_stats.items(), key=lambda x: x[1]['items'], reverse=True)
    for name, stats in sorted_people:
        day_count = len(stats['days'])
        lines.append(f"· {name}：汇报 {day_count}天 ｜ 成果 {stats['items']}项")

    # 未提交人员
    missing_people = [user_id_to_name.get(uid, uid) for uid in required_user_ids if uid not in all_submitters]
    if missing_people:
        lines.append(f"")
        lines.append(f"<font color=\"warning\">⚠️ 本周未汇报：{'、'.join(missing_people)}</font>")
    lines.append(f"")

    # 各业务领域成果
    if domain_results:
        lines.append(f"<font color=\"info\">▎各业务领域成果</font>")
        lines.append(f"")
        domain_order = ['📊 数据自动化', '📋 日报体系', '📝 行政制度', '📑 智能表格', '📅 工作计划', '💼 其他业务']
        active_domains = [d for d in domain_order if d in domain_results]
        # 按成果数排序
        active_domains.sort(key=lambda d: domain_results[d]['count'], reverse=True)

        for domain in active_domains:
            info = domain_results[domain]
            lines.append(f"<font color=\"comment\">{domain}</font>（{info['count']}项成果，{len(info['people'])}人参与）")
            # 取前3条代表性成果
            shown = info['items'][:3]
            for name, item in shown:
                lines.append(f"  · {name}：{truncate(item, 70)}")
            if len(info['items']) > 3:
                lines.append(f"  …还有 {len(info['items']) - 3} 项")
            lines.append(f"")

    # 待办与卡点
    if all_pending:
        lines.append(f"<font color=\"warning\">▎待办与卡点（{len(all_pending)}条）</font>")
        for name, date, item in all_pending[:5]:
            lines.append(f"  · {name}（{date}）：{item}")
        if len(all_pending) > 5:
            lines.append(f"  …还有 {len(all_pending) - 5} 条待处理")
        lines.append(f"")

    # 下周关注
    lines.append(f"<font color=\"comment\">▎下周关注</font>")
    lines.append(f"  · 持续跟进本周未完成事项")
    if missing_people:
        lines.append(f"  · 关注未汇报人员情况：{'、'.join(missing_people)}")
    lines.append(f"")

    lines.append(f"<font color=\"comment\">— 优居虾 GERD智能周报 自动生成 —</font>")

    return '\n'.join(lines)

# ============================================================
# 推送
# ============================================================

def send_wechat_webhook(content):
    max_bytes = 4000
    content_bytes = content.encode('utf-8')
    if len(content_bytes) > max_bytes:
        content = content.encode('utf-8')[:3950].decode('utf-8', errors='ignore')
        content_bytes = content.encode('utf-8')

    data = {"msgtype": "markdown", "markdown": {"content": content}}
    response = requests.post(WEBHOOK_URL, headers={"Content-Type": "application/json"},
                           data=json.dumps(data), timeout=30)
    result = response.json()
    if result.get('errcode') != 0:
        print(f"推送失败: {result}")
        return False
    return True

# ============================================================
# 主流程
# ============================================================

def main():
    print(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] 开始执行GERD智能周报推送")

    token = get_access_token()
    if not token:
        print("获取access_token失败")
        return

    user_id_to_name, name_to_user_id = get_user_mapping(token)
    required_user_ids = read_required_reporters(token)
    print(f"需汇报人员: {len(required_user_ids)}人")

    # 获取本周数据
    week_start, week_end = get_week_range()
    week_start_ms = int(week_start.timestamp() * 1000)
    week_end_ms = int(week_end.timestamp() * 1000)

    all_records = read_all_records(token)
    week_records = []
    for record in all_records:
        create_time_ms = int(record.get('create_time', 0))
        if not (week_start_ms <= create_time_ms <= week_end_ms):
            continue
        creator_name = record.get('creator_name', '')
        values = record.get('values', {})
        def get_text(field):
            vals = values.get(field, [])
            return ''.join([i.get('text', '') for i in vals]) if vals else ''

        week_records.append({
            'creator_name': creator_name,
            'create_time': datetime.fromtimestamp(create_time_ms / 1000),
            'date': datetime.fromtimestamp(create_time_ms / 1000).strftime('%Y-%m-%d'),
            'summary': get_text('今日总结'),
            'chat1': get_text('今日面聊1'),
            'chat2': get_text('今日面聊2'),
            'remark': get_text('备注'),
        })

    print(f"本周记录数: {len(week_records)}")

    if not week_records:
        print("本周无记录，退出")
        return

    content = build_weekly_report(required_user_ids, week_records, name_to_user_id, user_id_to_name, week_start, week_end)

    print(f"\n📤 推送内容:\n{content}")
    success = send_wechat_webhook(content)
    if success:
        print("✅ 周报推送成功")
    else:
        print("❌ 周报推送失败")

if __name__ == "__main__":
    main()
