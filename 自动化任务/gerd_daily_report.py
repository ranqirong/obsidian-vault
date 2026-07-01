#!/usr/bin/env python3
"""
GERD智能日报自动化推送脚本 v4.2
v4.2 更新：
- 摘要式推送格式（v4.1确认版）：标题 | 汇报概况 | 今日重点成果 | 待办与卡点 | 明日重点
- 按业务领域聚合，每个领域只取1条重点成果，不再堆砌
- 分页读取全部记录，避免limit截断
- 去重：相同条目自动合并
- 精准过滤AI总结包装文本
"""

import requests
import json
from datetime import datetime, timedelta
import re

# 企业微信应用配置
CORP_ID = "ww08599edfddb8a7f7"
CORP_SECRET = "9JC0zgRmhlZdtLR3cotpfilHEKTOeJ-mliH-SC-nlo8"
DOC_ID = "dcDtYGNt5oVeRZ4iKiKejUmDisLxAqWlJy8IJw4H_sG7fohtT6wIFlI5oJ59SQ1h8XHkrJyk4IwavyrDZuQ7tfng"

# 推送地址（正式群）
TEST_WEBHOOK_URL = "https://qyapi.weixin.qq.com/cgi-bin/webhook/send?key=73f79b86-65cc-4fb4-9ad6-9fb78e56bed2"
FORMAL_WEBHOOK_URL = "https://qyapi.weixin.qq.com/cgi-bin/webhook/send?key=d48b52de-b313-4304-b470-514721427ac7"
WEBHOOK_URL = FORMAL_WEBHOOK_URL


def get_access_token():
    """获取access_token"""
    url = f"https://qyapi.weixin.qq.com/cgi-bin/gettoken?corpid={CORP_ID}&corpsecret={CORP_SECRET}"
    resp = requests.get(url, timeout=30).json()
    return resp.get('access_token', '')


def get_user_mapping(token):
    """获取通讯录，建立userid<->name双向映射"""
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
    """读取需汇报人员名单（子表tYwHC8）"""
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
    """分页读取智能表格全部记录（API单次最多返回100条）"""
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


def read_gerd_daily(token):
    """读取GERD智能日报内容（主表q979lj）
    ⚠️ 只读取当天00:00:00 ~ 23:59:59的记录
    ⚠️ v4.1+: 分页获取全部记录，避免limit截断导致漏数据
    """
    all_records = read_all_records(token)
    if not all_records:
        return []

    now = datetime.now()
    today_start = int(datetime(now.year, now.month, now.day).timestamp() * 1000)
    today_end = today_start + 86400000 - 1

    records = []
    for record in all_records:
        create_time_ms = int(record.get('create_time', 0))
        if not (today_start <= create_time_ms <= today_end):
            continue

        creator_name = record.get('creator_name', '')
        values = record.get('values', {})

        def get_text(field):
            vals = values.get(field, [])
            return ''.join([i.get('text', '') for i in vals]) if vals else ''

        records.append({
            'creator_name': creator_name,
            'create_time': datetime.fromtimestamp(create_time_ms / 1000).strftime('%H:%M'),
            'summary': get_text('今日总结'),
            'chat1': get_text('今日面聊1'),
            'chat2': get_text('今日面聊2'),
            'remark': get_text('备注'),
        })
    return records


# ============================================================
# 内容分类与提取
# ============================================================

# AI总结包装文本 - 需要过滤的行
AI_WRAP_PATTERNS = [
    '·今日工作', '更新要点', '完整总结',
    '根据您今天', '以下是今日', '以下是今日工作总结',
    '今日工作总结及明日工作', '明日工作计划', '明日工作计划：', '今日工作总结',
    '明日工作计',
]

def extract_key_items(text):
    """将总结文本拆分为独立的条目列表，过滤AI包装文本"""
    if not text:
        return []
    items = []
    seen = set()
    for line in text.split('\n'):
        line = line.strip()
        if not line:
            continue
        # 过滤AI总结包装文本
        skip = False
        for pattern in AI_WRAP_PATTERNS:
            if pattern in line:
                skip = True
                break
        if skip:
            continue
        if line.startswith('好的，') and '根据您今天' in line:
            continue
        # 去除序号前缀
        cleaned = re.sub(r'^\d+[、.\.）)\s]+', '', line)
        cleaned = re.sub(r'^[-•·]\s*', '', cleaned)
        # 跳过"●"开头的纯分类标签
        if cleaned.startswith('●'):
            cleaned = re.sub(r'^●\s*', '', cleaned)
            if not cleaned:
                continue
        # 去重
        if cleaned in seen:
            continue
        if len(cleaned) < 8:
            continue
        seen.add(cleaned)
        items.append(cleaned)
    return items


def classify_item(text):
    """将一条总结内容分类：pending > problem > achievement > other"""
    # 跳过非实质内容
    skip_kw = ['根据通知', '收到通知', '收到集团', '根据新版', '根据您的资料']
    for kw in skip_kw:
        if text.startswith(kw):
            return None

    # 跳过纯描述性段落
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

    other_kw = ['讨论', '方向', '分享', '培训', '规划', '想法']
    for kw in other_kw:
        if kw in text:
            return 'other'

    return 'other'


# ============================================================
# 业务领域分类关键词
# ============================================================

DOMAIN_KEYWORDS = {
    '📊 数据自动化': ['数据', '看板', '自动化', '导出', '报表', 'Uclaw', 'UClaw', 'U+', 'MCP', '绑定', 'dashboard', 'SQL', 'ETL', '数据链', '系统', '接口', '同步', '付费', '入职', '回调'],
    '📋 日报体系': ['日报', '智能总结', '面聊', '模板', '通报', '填写', '规范', '考核', 'GERD', '汇报', '知识库', '机器人'],
    '📝 行政制度': ['岗位说明书', 'SOP', '通知', '制度', '薪酬', '提成', '奖金', '效率改革', '月初', '财务', '人事', '档案', '考勤', '提成方案', '薪酬规则', '应用号配置', '解约', '收费', '发文', '会员费'],
    '📑 智能表格': ['智能表格', '审批流', '创建规则', '权限', 'smartsheet'],
    '📅 工作计划': ['计划', '会议', '述职', '纪要', '跟表', '共创会'],
}

def classify_domain(text):
    """根据关键词判断内容属于哪个业务领域"""
    for domain, kws in DOMAIN_KEYWORDS.items():
        if any(kw in text for kw in kws):
            return domain
    return '💼 其他业务'


def truncate(text, max_len=80):
    """截断超长文本"""
    if len(text) > max_len:
        return text[:max_len] + '…'
    return text


# ============================================================
# 构建报告 - v4.2 摘要式格式
# ============================================================

def build_report(required_user_ids, today_records, name_to_user_id, user_id_to_name):
    """构建v4.2摘要格式日报推送内容"""
    today_str = datetime.now().strftime("%Y-%m-%d")
    today_date_obj = datetime.now()
    required_total = len(required_user_ids)
    submitted_count = len(today_records)

    # 汇报概况
    submitted = set()
    for rec in today_records:
        uid = name_to_user_id.get(rec['creator_name'], '')
        if uid:
            submitted.add(uid)
    not_submitted = [user_id_to_name.get(uid, uid) for uid in required_user_ids if uid not in submitted]

    # 分类统计：按业务领域聚合
    domain_results = {}  # domain -> { 'people': set(), 'items': [(name, item)] }
    all_pending = []
    total_achievements = 0

    for rec in today_records:
        name = rec['creator_name']
        items = extract_key_items(rec['summary'])
        for item in items:
            cat = classify_item(item)
            if cat is None:
                continue
            if cat in ('pending', 'problem'):
                all_pending.append((name, truncate(item, 80)))
            elif cat == 'achievement':
                total_achievements += 1
                domain = classify_domain(item)
                if domain not in domain_results:
                    domain_results[domain] = {'people': set(), 'items': []}
                domain_results[domain]['people'].add(name)
                domain_results[domain]['items'].append((name, item))

    # 构建报告
    lines = []

    # Header
    weekday_map = {0: '周一', 1: '周二', 2: '周三', 3: '周四', 4: '周五', 5: '周六', 6: '周日'}
    weekday = weekday_map.get(today_date_obj.weekday(), '')
    lines.append(f"<font color=\"info\">📊 GERD智能日报 · {today_str}（{weekday}）</font>")
    lines.append(f"")

    # Summary stats
    if not_submitted:
        ns_str = '、'.join(not_submitted)
        lines.append(f"应汇报 {required_total}人 ｜ 已提交 {submitted_count}人 ｜ 未提交 {required_total - submitted_count}人")
        lines.append(f"未提交：{ns_str}")
    else:
        lines.append(f"应汇报 {required_total}人 ｜ 已提交 {submitted_count}人（全员 ✅）")
    lines.append(f"")

    # Domain summary
    domain_order = ['📊 数据自动化', '📋 日报体系', '📝 行政制度', '📑 智能表格', '📅 工作计划', '💼 其他业务']
    active_domains = [d for d in domain_order if d in domain_results]

    if active_domains:
        lines.append(f"<font color=\"info\">▎今日重点成果</font>")
        lines.append(f"")
        for domain in active_domains:
            info = domain_results[domain]
            cover = len(info['people'])
            items = info['items']
            # Take only the first (most representative) item
            best_name, best_item = items[0]
            lines.append(f"<font color=\"comment\">{domain}</font>（{cover}人参与）")
            lines.append(f"  {truncate(best_item, 75)}")
            lines.append(f"")

        # Show total achievements count
        lines.append(f"今日共产生 **{total_achievements}** 项成果")
        lines.append(f"")
    else:
        lines.append(f"今日暂无成果记录")
        lines.append(f"")

    # Pending & problems
    pending_count = len(all_pending)
    if pending_count > 0:
        lines.append(f"<font color=\"warning\">▎待办与卡点（{pending_count}条）</font>")
        for name, item in all_pending[:3]:
            lines.append(f"  · {name}：{truncate(item, 65)}")
        if pending_count > 3:
            lines.append(f"  …还有 {pending_count - 3} 条待处理")
        lines.append(f"")

    # Tomorrow plans
    tomorrow_lines = []
    for rec in today_records:
        name = rec['creator_name']
        summary = rec['summary']
        in_tomorrow = False
        for line in summary.split('\n'):
            s = line.strip()
            # Skip AI wrapper lines
            skip = False
            for pattern in AI_WRAP_PATTERNS:
                if pattern in s:
                    skip = True
                    break
            if skip:
                continue
            if '明日' in s or '明天' in s:
                in_tomorrow = True
                continue
            if in_tomorrow:
                cleaned = re.sub(r'^\d+[、.\.）)\s]+', '', s)
                cleaned = re.sub(r'^[-•·]\s*', '', cleaned)
                if cleaned and len(cleaned) > 6:
                    tomorrow_lines.append((name, truncate(cleaned, 65)))
                    break  # One per person

    if tomorrow_lines:
        lines.append(f"<font color=\"comment\">▎明日重点</font>")
        for name, plan in tomorrow_lines[:4]:
            lines.append(f"  · {name}：{plan}")
        lines.append(f"")

    # Footer
    lines.append(f"<font color=\"comment\">— 优居虾 GERD智能日报1.0 自动生成 —</font>")

    return '\n'.join(lines)


# ============================================================
# 推送
# ============================================================

def send_wechat_webhook(content):
    """发送Markdown消息到企业微信群"""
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


def main():
    print(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] 开始执行GERD智能日报推送")

    token = get_access_token()
    if not token:
        print("获取access_token失败")
        return

    user_id_to_name, name_to_user_id = get_user_mapping(token)
    required_user_ids = read_required_reporters(token)
    print(f"需汇报人员: {len(required_user_ids)}人")

    today_records = read_gerd_daily(token)
    print(f"今日记录数: {len(today_records)}")

    content = build_report(required_user_ids, today_records, name_to_user_id, user_id_to_name)

    # 推送
    print(f"\n📤 推送内容:\n{content}")
    success = send_wechat_webhook(content)
    if success:
        print("✅ 推送成功")
    else:
        print("❌ 推送失败")


if __name__ == "__main__":
    main()
