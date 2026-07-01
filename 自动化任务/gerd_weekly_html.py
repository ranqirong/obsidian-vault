#!/usr/bin/env python3
"""
GERD智能周报 HTML 生成脚本 v1.0
基于GERD智能日报1.0数据，生成精美HTML周报文件
支持对比前两周数据
"""

import requests
import json
from datetime import datetime, timedelta
import re
import os

# 企业微信应用配置
CORP_ID = "ww08599edfddb8a7f7"
CORP_SECRET = "9JC0zgRmhlZdtLR3cotpfilHEKTOeJ-mliH-SC-nlo8"
DOC_ID = "dcDtYGNt5oVeRZ4iKiKejUmDisLxAqWlJy8IJw4H_sG7fohtT6wIFlI5oJ59SQ1h8XHkrJyk4IwavyrDZuQ7tfng"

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

def read_all_records(token):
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

def get_week_ranges():
    """获取三周范围：覆盖所有有数据的时间"""
    now = datetime.now()
    # 本周一
    this_monday = now - timedelta(days=now.weekday())
    # 往前推到6月9日（有数据的起始）
    week3_start = datetime(2026, 6, 9, 0, 0, 0)
    week3_end = datetime(2026, 6, 15, 23, 59, 59)
    
    week2_start = datetime(2026, 6, 16, 0, 0, 0)
    week2_end = datetime(2026, 6, 22, 23, 59, 59)
    
    # 本周（到今天）
    week1_start = datetime(2026, 6, 23, 0, 0, 0)
    week1_end = now

    three_weeks_start = week3_start
    three_weeks_end = now

    return {
        'week3': (week3_start, week3_end),   # 6/9-6/15
        'week2': (week2_start, week2_end),   # 6/16-6/22
        'week1': (week1_start, week1_end),   # 6/23-6/29
        'all': (three_weeks_start, three_weeks_end),
    }

def filter_records_by_week(all_records, start_ms, end_ms, name_to_user_id, user_id_to_name):
    """过滤指定时间范围的记录"""
    records = []
    for record in all_records:
        create_time_ms = int(record.get('create_time', 0))
        if not (start_ms <= create_time_ms <= end_ms):
            continue
        creator_name = record.get('creator_name', '')
        values = record.get('values', {})
        def get_text(field):
            vals = values.get(field, [])
            return ''.join([i.get('text', '') for i in vals]) if vals else ''
        dt = datetime.fromtimestamp(create_time_ms / 1000)
        records.append({
            'creator_name': creator_name,
            'create_time': dt,
            'date': dt.strftime('%Y-%m-%d'),
            'summary': get_text('今日总结'),
        })
    return records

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
# 数据分析
# ============================================================

def analyze_week(records, required_user_ids, name_to_user_id, user_id_to_name):
    """分析一周的数据"""
    stats = {
        'total_records': len(records),
        'daily_records': {},
        'person_stats': {},
        'domain_stats': {},
        'pending_items': [],
        'achievements': [],
    }

    # 按天统计
    for rec in records:
        date = rec['date']
        if date not in stats['daily_records']:
            stats['daily_records'][date] = []
        stats['daily_records'][date].append(rec)

        # 按人统计
        name = rec['creator_name']
        if name not in stats['person_stats']:
            stats['person_stats'][name] = {
                'days': set(),
                'achievements': 0,
                'pending': 0,
                'items': [],
                'domains': {},
            }
        stats['person_stats'][name]['days'].add(date)

        # 分类条目
        items = extract_key_items(rec['summary'])
        for item in items:
            cat = classify_item(item)
            if cat is None:
                continue
            if cat in ('pending', 'problem'):
                stats['person_stats'][name]['pending'] += 1
                stats['pending_items'].append((name, date, item))
            elif cat == 'achievement':
                stats['person_stats'][name]['achievements'] += 1
                stats['achievements'].append((name, date, item))
                stats['person_stats'][name]['items'].append(item)

                domain = classify_domain(item)
                if domain not in stats['person_stats'][name]['domains']:
                    stats['person_stats'][name]['domains'][domain] = 0
                stats['person_stats'][name]['domains'][domain] += 1

                if domain not in stats['domain_stats']:
                    stats['domain_stats'][domain] = {'count': 0, 'people': set()}
                stats['domain_stats'][domain]['count'] += 1
                stats['domain_stats'][domain]['people'].add(name)

    # 计算汇报率
    all_submitters = set(stats['person_stats'].keys())
    stats['submit_rate'] = len(all_submitters) / len(required_user_ids) * 100 if required_user_ids else 0
    stats['submit_count'] = len(all_submitters)
    stats['total_achievements'] = len(stats['achievements'])
    stats['total_pending'] = len(stats['pending_items'])

    return stats

# ============================================================
# HTML 生成
# ============================================================

def generate_html(week1_stats, week2_stats, week3_stats, all_stats, weeks_info):
    """生成精美HTML周报"""

    week1_label = f"{weeks_info['week1'][0].strftime('%m月%d日')} - {weeks_info['week1'][1].strftime('%m月%d日')}"
    week2_label = f"{weeks_info['week2'][0].strftime('%m月%d日')} - {weeks_info['week2'][1].strftime('%m月%d日')}"
    week3_label = f"{weeks_info['week3'][0].strftime('%m月%d日')} - {weeks_info['week3'][1].strftime('%m月%d日')}"

    # 人员角色映射
    role_map = {
        '冉启荣': '业务策略中心总经理',
        '王冬梅': 'PMO专员',
        '于羽燕': '财务中心',
        '郝立波': '人力行政中心',
        '邓蓉': '行政中心',
        '罗婧': '董事长助理',
        '莫长君': '联席CEO助理',
        '李治能': '产品总监',
    }

    avatar_colors = {
        '冉启荣': 'linear-gradient(135deg,#667eea,#764ba2)',
        '王冬梅': 'linear-gradient(135deg,#f093fb,#f5576c)',
        '于羽燕': 'linear-gradient(135deg,#4ade80,#22d3ee)',
        '郝立波': 'linear-gradient(135deg,#fb923c,#f59e0b)',
        '邓蓉': 'linear-gradient(135deg,#c084fc,#a855f7)',
        '罗婧': 'linear-gradient(135deg,#34d399,#059669)',
        '莫长君': 'linear-gradient(135deg,#94a3b8,#64748b)',
        '李治能': 'linear-gradient(135deg,#60a5fa,#3b82f6)',
    }

    # 合并所有人员统计
    all_people = set(week1_stats['person_stats'].keys()) | \
                 set(week2_stats['person_stats'].keys()) | \
                 set(week3_stats['person_stats'].keys())

    # 按成果数排序
    sorted_people = sorted(all_people, key=lambda p: (
        week1_stats['person_stats'].get(p, {}).get('achievements', 0) +
        week2_stats['person_stats'].get(p, {}).get('achievements', 0) +
        week3_stats['person_stats'].get(p, {}).get('achievements', 0)
    ), reverse=True)

    # 计算环比
    w1_ach = week1_stats['total_achievements']
    w2_ach = week2_stats['total_achievements']
    w3_ach = week3_stats['total_achievements']

    w2_to_w1_change = ((w1_ach - w2_ach) / w2_ach * 100) if w2_ach > 0 else 0
    w3_to_w2_change = ((w2_ach - w3_ach) / w3_ach * 100) if w3_ach > 0 else 0

    total_records = all_stats['total_records']
    total_achievements = all_stats['total_achievements']
    unique_people = len(all_people)

    # 领域分布
    all_domains = {}
    for stats in [week1_stats, week2_stats, week3_stats]:
        for domain, info in stats['domain_stats'].items():
            if domain not in all_domains:
                all_domains[domain] = {'count': 0, 'people': set()}
            all_domains[domain]['count'] += info['count']
            all_domains[domain]['people'] |= info['people']

    # 生成人员卡片 HTML
    person_cards_html = ""
    for name in sorted_people:
        role = role_map.get(name, '')
        color = avatar_colors.get(name, 'linear-gradient(135deg,#888,#666)')
        initial = name[0]

        w1 = week1_stats['person_stats'].get(name, {})
        w2 = week2_stats['person_stats'].get(name, {})
        w3 = week3_stats['person_stats'].get(name, {})

        w1_days = len(w1.get('days', set()))
        w2_days = len(w2.get('days', set()))
        w3_days = len(w3.get('days', set()))
        total_days = w1_days + w2_days + w3_days

        w1_ach_count = w1.get('achievements', 0)
        w2_ach_count = w2.get('achievements', 0)
        w3_ach_count = w3.get('achievements', 0)
        total_ach = w1_ach_count + w2_ach_count + w3_ach_count

        # 获取主要成果（本周前5条）
        w1_items = w1.get('items', [])
        w2_items = w2.get('items', [])
        w3_items = w3.get('items', [])
        recent_items = w3_items[:3] + w2_items[:2]  # 本周3条 + 上周2条

        items_html = ""
        for item in recent_items[:5]:
            items_html += f'<li>{truncate(item, 90)}</li>'

        person_cards_html += f'''
      <div class="person-card">
        <div class="person-header">
          <div class="avatar" style="background:{color};">{initial}</div>
          <div>
            <div class="person-name">{name}</div>
            <div class="person-role">{role}</div>
          </div>
        </div>
        <div class="person-stats">
          <span class="stat-badge badge-blue">{total_days}天汇报</span>
          <span class="stat-badge badge-green">{total_ach}项成果</span>
        </div>
        <ul class="achievement-list">
          {items_html}
        </ul>
      </div>'''

    # 领域分布 HTML
    domain_html = ""
    domain_order = ['📊 数据自动化', '📋 日报体系', '📝 行政制度', '📑 智能表格', '📅 工作计划', '💼 其他业务']
    for domain in domain_order:
        if domain in all_domains:
            info = all_domains[domain]
            domain_html += f'''
      <div class="cat-item">
        <div class="cat-num">{info['count']}</div>
        <div class="cat-label">{domain}</div>
        <div style="font-size:11px;color:rgba(255,255,255,0.4);margin-top:2px;">{len(info['people'])}人</div>
      </div>'''

    # 周对比表格
    def trend_html(val, prev):
        if prev == 0:
            return '<span class="trend-flat">-</span>'
        change = (val - prev) / prev * 100
        if change > 0:
            return f'<span class="trend-up">+{change:.1f}%</span>'
        elif change < 0:
            return f'<span class="trend-down">{change:.1f}%</span>'
        else:
            return '<span class="trend-flat">持平</span>'

    # 生成 HTML
    html = f'''<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>GERD 周报 | {week1_label}</title>
<style>
  @import url('https://fonts.googleapis.com/css2?family=Noto+Sans+SC:wght@300;400;500;700;900&display=swap');

  * {{ margin: 0; padding: 0; box-sizing: border-box; }}

  body {{
    font-family: 'Noto Sans SC', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
    background: linear-gradient(135deg, #0f0c29 0%, #302b63 50%, #24243e 100%);
    color: #e8e8e8;
    min-height: 100vh;
    padding: 40px 20px;
  }}

  .container {{
    max-width: 1100px;
    margin: 0 auto;
  }}

  .header {{
    text-align: center;
    padding: 50px 40px;
    background: linear-gradient(135deg, rgba(102,126,234,0.3), rgba(118,75,162,0.3));
    border-radius: 24px;
    border: 1px solid rgba(255,255,255,0.08);
    backdrop-filter: blur(10px);
    margin-bottom: 32px;
    position: relative;
    overflow: hidden;
  }}
  .header::before {{
    content: '';
    position: absolute;
    top: -50%;
    left: -50%;
    width: 200%;
    height: 200%;
    background: radial-gradient(circle at 30% 40%, rgba(102,126,234,0.15), transparent 60%);
    animation: float 8s ease-in-out infinite;
  }}
  @keyframes float {{
    0%, 100% {{ transform: translateY(0) rotate(0deg); }}
    50% {{ transform: translateY(-20px) rotate(2deg); }}
  }}
  .header h1 {{
    font-size: 36px;
    font-weight: 900;
    background: linear-gradient(135deg, #667eea, #a78bfa, #f093fb);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
    position: relative;
    letter-spacing: 2px;
  }}
  .header .subtitle {{
    font-size: 16px;
    color: rgba(255,255,255,0.6);
    margin-top: 8px;
    position: relative;
  }}
  .header .tag {{
    display: inline-block;
    margin-top: 16px;
    padding: 6px 20px;
    background: rgba(102,126,234,0.2);
    border: 1px solid rgba(102,126,234,0.3);
    border-radius: 20px;
    font-size: 13px;
    color: #a78bfa;
    position: relative;
  }}

  .kpi-row {{
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(180px, 1fr));
    gap: 16px;
    margin-bottom: 32px;
  }}
  .kpi-card {{
    background: rgba(255,255,255,0.04);
    border: 1px solid rgba(255,255,255,0.08);
    border-radius: 16px;
    padding: 24px;
    text-align: center;
    backdrop-filter: blur(8px);
    transition: transform 0.3s, box-shadow 0.3s;
  }}
  .kpi-card:hover {{
    transform: translateY(-4px);
    box-shadow: 0 12px 40px rgba(102,126,234,0.2);
  }}
  .kpi-card .number {{
    font-size: 42px;
    font-weight: 900;
    background: linear-gradient(135deg, #667eea, #f093fb);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
  }}
  .kpi-card .label {{
    font-size: 13px;
    color: rgba(255,255,255,0.5);
    margin-top: 4px;
  }}

  .section {{
    background: rgba(255,255,255,0.03);
    border: 1px solid rgba(255,255,255,0.06);
    border-radius: 20px;
    padding: 32px;
    margin-bottom: 24px;
    backdrop-filter: blur(8px);
  }}
  .section-title {{
    font-size: 22px;
    font-weight: 700;
    margin-bottom: 20px;
    display: flex;
    align-items: center;
    gap: 10px;
  }}
  .section-title .icon {{
    width: 32px;
    height: 32px;
    border-radius: 10px;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 16px;
  }}

  .compare-table {{
    width: 100%;
    border-collapse: collapse;
    font-size: 14px;
  }}
  .compare-table th {{
    padding: 12px 16px;
    text-align: center;
    background: rgba(102,126,234,0.15);
    border-bottom: 2px solid rgba(102,126,234,0.3);
    color: #a78bfa;
    font-weight: 600;
    font-size: 13px;
    text-transform: uppercase;
    letter-spacing: 1px;
  }}
  .compare-table th:first-child {{ text-align: left; border-radius: 10px 0 0 0; }}
  .compare-table th:last-child {{ border-radius: 0 10px 0 0; }}
  .compare-table td {{
    padding: 12px 16px;
    text-align: center;
    border-bottom: 1px solid rgba(255,255,255,0.05);
  }}
  .compare-table td:first-child {{
    text-align: left;
    font-weight: 600;
    color: #e0e0e0;
  }}
  .compare-table tr:hover td {{
    background: rgba(102,126,234,0.05);
  }}
  .trend-up {{ color: #4ade80; font-weight: 700; }}
  .trend-down {{ color: #f87171; font-weight: 700; }}
  .trend-flat {{ color: #94a3b8; }}

  .person-grid {{
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(320px, 1fr));
    gap: 16px;
  }}
  .person-card {{
    background: rgba(255,255,255,0.03);
    border: 1px solid rgba(255,255,255,0.06);
    border-radius: 16px;
    padding: 24px;
    transition: transform 0.3s, box-shadow 0.3s;
  }}
  .person-card:hover {{
    transform: translateY(-3px);
    box-shadow: 0 8px 30px rgba(102,126,234,0.15);
  }}
  .person-header {{
    display: flex;
    align-items: center;
    gap: 12px;
    margin-bottom: 16px;
  }}
  .avatar {{
    width: 44px;
    height: 44px;
    border-radius: 14px;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 18px;
    font-weight: 700;
    color: #fff;
    flex-shrink: 0;
  }}
  .person-name {{
    font-size: 16px;
    font-weight: 700;
  }}
  .person-role {{
    font-size: 12px;
    color: rgba(255,255,255,0.4);
  }}
  .person-stats {{
    display: flex;
    gap: 8px;
    flex-wrap: wrap;
    margin-bottom: 14px;
  }}
  .stat-badge {{
    padding: 4px 10px;
    border-radius: 8px;
    font-size: 11px;
    font-weight: 500;
  }}
  .badge-blue {{ background: rgba(102,126,234,0.15); color: #818cf8; }}
  .badge-green {{ background: rgba(74,222,128,0.15); color: #4ade80; }}
  .badge-purple {{ background: rgba(167,139,250,0.15); color: #a78bfa; }}
  .badge-orange {{ background: rgba(251,146,60,0.15); color: #fb923c; }}

  .achievement-list {{
    list-style: none;
    padding: 0;
  }}
  .achievement-list li {{
    padding: 8px 0;
    font-size: 13px;
    color: rgba(255,255,255,0.7);
    border-bottom: 1px solid rgba(255,255,255,0.04);
    line-height: 1.5;
    position: relative;
    padding-left: 16px;
  }}
  .achievement-list li::before {{
    content: '▸';
    position: absolute;
    left: 0;
    color: #667eea;
  }}

  .category-row {{
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(150px, 1fr));
    gap: 12px;
    margin-top: 16px;
  }}
  .cat-item {{
    text-align: center;
    padding: 16px;
    background: rgba(255,255,255,0.03);
    border-radius: 12px;
    border: 1px solid rgba(255,255,255,0.05);
  }}
  .cat-item .cat-num {{
    font-size: 28px;
    font-weight: 900;
  }}
  .cat-item .cat-label {{
    font-size: 12px;
    color: rgba(255,255,255,0.5);
    margin-top: 4px;
  }}

  .summary-box {{
    background: linear-gradient(135deg, rgba(102,126,234,0.1), rgba(118,75,162,0.1));
    border: 1px solid rgba(102,126,234,0.2);
    border-radius: 16px;
    padding: 28px;
    margin-bottom: 24px;
  }}
  .summary-box h3 {{
    font-size: 16px;
    font-weight: 700;
    color: #a78bfa;
    margin-bottom: 12px;
  }}
  .summary-box p {{
    font-size: 14px;
    line-height: 1.8;
    color: rgba(255,255,255,0.75);
  }}
  .summary-box ul {{
    list-style: none;
    padding: 0;
  }}
  .summary-box ul li {{
    padding: 6px 0;
    font-size: 14px;
    line-height: 1.6;
    color: rgba(255,255,255,0.75);
    padding-left: 20px;
    position: relative;
  }}
  .summary-box ul li::before {{
    content: '✦';
    position: absolute;
    left: 0;
    color: #667eea;
  }}

  .footer {{
    text-align: center;
    padding: 24px;
    font-size: 12px;
    color: rgba(255,255,255,0.3);
  }}

  @media (max-width: 640px) {{
    .header h1 {{ font-size: 24px; }}
    .kpi-row {{ grid-template-columns: repeat(2, 1fr); }}
    .person-grid {{ grid-template-columns: 1fr; }}
    .section {{ padding: 20px; }}
  }}
</style>
</head>
<body>
<div class="container">

  <!-- Header -->
  <div class="header">
    <h1>📊 GERD 三周分析报告</h1>
    <div class="subtitle">2026年{week3_label} · 集团效率改革部</div>
    <div class="tag">数据来源：GERD智能日报1.0 · 共{total_records}条记录</div>
  </div>

  <!-- KPI -->
  <div class="kpi-row">
    <div class="kpi-card">
      <div class="number">{total_records}</div>
      <div class="label">总日报记录</div>
    </div>
    <div class="kpi-card">
      <div class="number">{total_achievements}</div>
      <div class="label">总成果数</div>
    </div>
    <div class="kpi-card">
      <div class="number">{unique_people}</div>
      <div class="label">汇报人数</div>
    </div>
    <div class="kpi-card">
      <div class="number">{week3_stats['total_records']}</div>
      <div class="label">第一周 ({week3_label})</div>
    </div>
    <div class="kpi-card">
      <div class="number">{week2_stats['total_records']}</div>
      <div class="label">第二周 ({week2_label})</div>
    </div>
    <div class="kpi-card">
      <div class="number">{week1_stats['total_records']}</div>
      <div class="label">本周 ({week1_label})</div>
    </div>
  </div>

  <!-- 三周对比 -->
  <div class="section">
    <div class="section-title">
      <div class="icon" style="background:rgba(102,126,234,0.2);">📈</div>
      三周核心指标对比
    </div>
    <table class="compare-table">
      <thead>
        <tr>
          <th>指标</th>
          <th>第一周 ({week3_label})</th>
          <th>第二周 ({week2_label})</th>
          <th>本周 ({week1_label})</th>
          <th>周环比</th>
        </tr>
      </thead>
      <tbody>
        <tr>
          <td>日报记录总数</td>
          <td>{week3_stats['total_records']}</td>
          <td>{week2_stats['total_records']}</td>
          <td>{week1_stats['total_records']}</td>
          <td>{trend_html(week1_stats['total_records'], week2_stats['total_records'])}</td>
        </tr>
        <tr>
          <td>成果总数</td>
          <td>{week3_stats['total_achievements']}</td>
          <td>{week2_stats['total_achievements']}</td>
          <td>{week1_stats['total_achievements']}</td>
          <td>{trend_html(week1_stats['total_achievements'], week2_stats['total_achievements'])}</td>
        </tr>
        <tr>
          <td>汇报人数</td>
          <td>{week3_stats['submit_count']}</td>
          <td>{week2_stats['submit_count']}</td>
          <td>{week1_stats['submit_count']}</td>
          <td>{trend_html(week1_stats['submit_count'], week2_stats['submit_count'])}</td>
        </tr>
        <tr>
          <td>待办/卡点</td>
          <td>{week3_stats['total_pending']}</td>
          <td>{week2_stats['total_pending']}</td>
          <td>{week1_stats['total_pending']}</td>
          <td>{trend_html(week1_stats['total_pending'], week2_stats['total_pending'])}</td>
        </tr>
      </tbody>
    </table>
  </div>

  <!-- 个人周报详情 -->
  <div class="section">
    <div class="section-title">
      <div class="icon" style="background:rgba(74,222,128,0.2);">🏆</div>
      个人周报详情
    </div>
    <div class="person-grid">
      {person_cards_html}
    </div>
  </div>

  <!-- 业务领域分布 -->
  <div class="section">
    <div class="section-title">
      <div class="icon" style="background:rgba(251,146,60,0.2);">🎯</div>
      三周业务领域分布
    </div>
    <div class="category-row">
      {domain_html}
    </div>
  </div>

  <!-- 本周重点成果 -->
  <div class="summary-box">
    <h3>📝 本周重点成果（{week1_label}）</h3>
    <ul>
'''

    # 添加本周重点成果
    w1_domains = week1_stats['domain_stats']
    domain_order = ['📊 数据自动化', '📋 日报体系', '📝 行政制度', '📑 智能表格', '📅 工作计划', '💼 其他业务']
    for domain in domain_order:
        if domain in w1_domains:
            info = w1_domains[domain]
            # 取1条代表性成果
            for name, date, item in week1_stats['achievements']:
                if classify_domain(item) == domain:
                    html += f'<li><strong>{domain}</strong>（{info["count"]}项成果，{len(info["people"])}人参与）：{truncate(item, 100)}</li>'
                    break

    html += f'''
    </ul>
  </div>

  <div class="footer">
    <p>📊 本报告由 GERD智能日报1.0 数据自动生成 · {datetime.now().strftime('%Y年%m月%d日')}</p>
    <p>数据覆盖：{week3_label} · 共{total_records}条日报记录 · {unique_people}名成员</p>
  </div>

</div>
</body>
</html>'''

    return html

# ============================================================
# 主流程
# ============================================================

def main():
    print(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] 开始生成GERD智能周报HTML")

    token = get_access_token()
    if not token:
        print("获取access_token失败")
        return

    user_id_to_name, name_to_user_id = get_user_mapping(token)

    # 读取需汇报人员
    url = f"https://qyapi.weixin.qq.com/cgi-bin/wedoc/smartsheet/get_records?access_token={token}"
    headers = {"Content-Type": "application/json"}
    data = {"docid": DOC_ID, "sheet_id": "tYwHC8", "key_type": "CELL_VALUE_KEY_TYPE_FIELD_ID", "limit": 100}
    response = requests.post(url, headers=headers, data=json.dumps(data), timeout=60)
    result = response.json()
    required_user_ids = []
    if result.get('errcode') == 0:
        for record in result.get('records', []):
            values = record.get('values', {})
            if 'fxbN7t' in values and values['fxbN7t']:
                user_id = values['fxbN7t'][0].get('user_id', '')
                if user_id:
                    required_user_ids.append(user_id)
    print(f"需汇报人员: {len(required_user_ids)}人")

    # 读取全部记录
    all_records = read_all_records(token)
    print(f"总记录数: {len(all_records)}")

    # 获取周范围
    weeks_info = get_week_ranges()

    # 过滤各周数据
    week3_start_ms = int(weeks_info['week3'][0].timestamp() * 1000)
    week3_end_ms = int(weeks_info['week3'][1].timestamp() * 1000)
    week2_start_ms = int(weeks_info['week2'][0].timestamp() * 1000)
    week2_end_ms = int(weeks_info['week2'][1].timestamp() * 1000)
    week1_start_ms = int(weeks_info['week1'][0].timestamp() * 1000)
    week1_end_ms = int(weeks_info['week1'][1].timestamp() * 1000)

    week3_records = filter_records_by_week(all_records, week3_start_ms, week3_end_ms, name_to_user_id, user_id_to_name)
    week2_records = filter_records_by_week(all_records, week2_start_ms, week2_end_ms, name_to_user_id, user_id_to_name)
    week1_records = filter_records_by_week(all_records, week1_start_ms, week1_end_ms, name_to_user_id, user_id_to_name)

    # 合并所有记录用于总体统计
    all_week_records = week1_records + week2_records + week3_records

    print(f"第一周记录: {len(week1_records)}")
    print(f"第二周记录: {len(week2_records)}")
    print(f"第三周记录: {len(week3_records)}")

    # 分析各周
    week1_stats = analyze_week(week1_records, required_user_ids, name_to_user_id, user_id_to_name)
    week2_stats = analyze_week(week2_records, required_user_ids, name_to_user_id, user_id_to_name)
    week3_stats = analyze_week(week3_records, required_user_ids, name_to_user_id, user_id_to_name)
    all_stats = analyze_week(all_week_records, required_user_ids, name_to_user_id, user_id_to_name)

    # 生成HTML
    html_content = generate_html(week1_stats, week2_stats, week3_stats, all_stats, weeks_info)

    # 保存文件
    filename = f"GERD周报_{weeks_info['week3'][0].strftime('%Y%m%d')}-{weeks_info['week1'][1].strftime('%Y%m%d')}.html"
    filepath = f"/root/.openclaw/workspace/{filename}"
    with open(filepath, 'w', encoding='utf-8') as f:
        f.write(html_content)

    print(f"\n✅ HTML周报已生成: {filepath}")
    print(f"文件大小: {len(html_content)} 字符")

if __name__ == "__main__":
    main()
