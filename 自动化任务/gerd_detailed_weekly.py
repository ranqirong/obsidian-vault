#!/usr/bin/env python3
"""
GERD详细周报 HTML 生成脚本 v2.0
参考之前双周报告格式，生成包含个人成果详情、对比分析、总结展望的完整版周报
"""

import requests
import json
from datetime import datetime, timedelta
import re
import os

CORP_ID = "ww08599edfddb8a7f7"
CORP_SECRET = "9JC0zgRmhlZdtLR3cotpfilHEKTOeJ-mliH-SC-nlo8"
DOC_ID = "dcDtYGNt5oVeRZ4iKiKejUmDisLxAqWlJy8IJw4H_sG7fohtT6wIFlI5oJ59SQ1h8XHkrJyk4IwavyrDZuQ7tfng"

def get_access_token():
    url = f"https://qyapi.weixin.qq.com/cgi-bin/gettoken?corpid={CORP_ID}&corpsecret={CORP_SECRET}"
    return requests.get(url, timeout=30).json().get('access_token', '')

def read_all_records(token):
    url = f"https://qyapi.weixin.qq.com/cgi-bin/wedoc/smartsheet/get_records?access_token={token}"
    headers = {"Content-Type": "application/json"}
    all_records = []
    offset = 0
    while True:
        data = {"docid": DOC_ID, "sheet_id": "q979lj", "limit": 100, "offset": offset}
        resp = requests.post(url, headers=headers, data=json.dumps(data), timeout=60).json()
        if resp.get('errcode') != 0:
            return all_records
        records = resp.get('records', [])
        all_records.extend(records)
        if len(records) < 100:
            break
        offset += 100
    return all_records

def read_required_reporters(token):
    url = f"https://qyapi.weixin.qq.com/cgi-bin/wedoc/smartsheet/get_records?access_token={token}"
    headers = {"Content-Type": "application/json"}
    data = {"docid": DOC_ID, "sheet_id": "tYwHC8", "key_type": "CELL_VALUE_KEY_TYPE_FIELD_ID", "limit": 100}
    resp = requests.post(url, headers=headers, data=json.dumps(data), timeout=60).json()
    reporters = []
    if resp.get('errcode') == 0:
        for r in resp.get('records', []):
            vals = r.get('values', {})
            if 'fxbN7t' in vals and vals['fxbN7t']:
                uid = vals['fxbN7t'][0].get('user_id', '')
                if uid:
                    reporters.append(uid)
    return reporters

def get_week_ranges():
    now = datetime.now()
    w3_start = datetime(2026, 6, 9, 0, 0, 0)
    w3_end = datetime(2026, 6, 15, 23, 59, 59)
    w2_start = datetime(2026, 6, 16, 0, 0, 0)
    w2_end = datetime(2026, 6, 22, 23, 59, 59)
    w1_start = datetime(2026, 6, 23, 0, 0, 0)
    w1_end = now
    return {
        'w3': (w3_start, w3_end),
        'w2': (w2_start, w2_end),
        'w1': (w1_start, w1_end),
    }

def filter_records(all_records, start_ms, end_ms):
    records = []
    for r in all_records:
        ct = int(r.get('create_time', 0))
        if not (start_ms <= ct <= end_ms):
            continue
        vals = r.get('values', {})
        def gt(f):
            v = vals.get(f, [])
            return ''.join([i.get('text', '') for i in v]) if v else ''
        dt = datetime.fromtimestamp(ct / 1000)
        records.append({
            'name': r.get('creator_name', ''),
            'time': dt,
            'date': dt.strftime('%Y-%m-%d'),
            'summary': gt('今日总结'),
        })
    return records

# 分类逻辑
AI_WRAP = ['·今日工作', '更新要点', '完整总结', '根据您今天', '以下是今日', '今日工作总结', '明日工作计划', '明日工作计']

def extract_items(text):
    if not text: return []
    items, seen = [], set()
    for line in text.split('\n'):
        line = line.strip()
        if not line: continue
        if any(p in line for p in AI_WRAP): continue
        if line.startswith('好的，') and '根据您今天' in line: continue
        c = re.sub(r'^\d+[、.\.）)\s]+', '', line)
        c = re.sub(r'^[-•·]\s*', '', c)
        if c.startswith('●'):
            c = re.sub(r'^●\s*', '', c)
            if not c: continue
        if c in seen or len(c) < 8: continue
        seen.add(c)
        items.append(c)
    return items

def classify(text):
    skip = ['根据通知', '收到通知', '收到集团', '根据新版']
    if any(text.startswith(k) for k in skip): return None
    if text.startswith('基于') and ('您的资料' in text or '您的工作' in text): return None
    pend = ['未解决', '未完全', '未修复', '未成功', '还未', '尚未', '卡点', '尝试中', '搭建中', '推进中', '进行中', '等待', '后续', '暂停', '准备后续', '待修复', '待解决', '待完成', '待确认', '待上线', '待开发', '准备']
    if any(k in text for k in pend): return 'pending'
    prob = ['错误', '异常', '失败', 'bug', '报错', '崩溃', '阻塞', '出现问题', '遇到问题']
    if any(k in text for k in prob): return 'problem'
    ach = ['完成', '实现', '修复', '搭建', '建立', '创建', '制作', '开通', '成功', '导出', '生成', '增加', '转移', '规范', '验证通过', '接入', '上线', '提交', '优化', '改进', '开发', '交付', '发布', '部署', '配置', '设置', '精简', '参加', '确认', '沟通', '指导', '推动', '宣导', '跟踪', '起草', '编辑', '纠正', '审核', '明确', '输出', '反馈', '切换', '处理', '申请', '讨论']
    if any(k in text for k in ach): return 'achievement'
    return 'other'

DOMAINS = {
    '📊 数据自动化': ['数据', '看板', '自动化', '导出', '报表', 'Uclaw', 'UClaw', 'U+', 'MCP', '绑定', 'dashboard', 'SQL', 'ETL', '数据链', '系统', '接口', '同步', '付费', '入职', '回调'],
    '📋 日报体系': ['日报', '智能总结', '面聊', '模板', '通报', '填写', '规范', '考核', 'GERD', '汇报', '知识库', '机器人'],
    '📝 行政制度': ['岗位说明书', 'SOP', '通知', '制度', '薪酬', '提成', '奖金', '效率改革', '月初', '财务', '人事', '档案', '考勤', '应用号配置', '解约', '收费', '发文', '会员费'],
    '📑 智能表格': ['智能表格', '审批流', '创建规则', '权限', 'smartsheet'],
    '📅 工作计划': ['计划', '会议', '述职', '纪要', '跟表', '共创会'],
}

def classify_domain(text):
    for d, kws in DOMAINS.items():
        if any(k in text for k in kws): return d
    return '💼 其他业务'

def truncate(t, n=80):
    return t[:n] + '…' if len(t) > n else t

# 人员信息
ROLES = {
    '冉启荣': '业务策略中心总经理',
    '王冬梅': 'PMO专员 / 数据自动化核心',
    '于羽燕': '财务中心 / 薪酬工具负责人',
    '郝立波': '人力行政中心',
    '邓蓉': '行政中心 / 管理协调',
    '罗婧': '董事长助理 / 日报体系',
    '莫长君': '联席CEO助理 / 平台业务线',
    '李治能': '产品总监',
}
AVATARS = {
    '冉启荣': 'linear-gradient(135deg,#667eea,#764ba2)',
    '王冬梅': 'linear-gradient(135deg,#f093fb,#f5576c)',
    '于羽燕': 'linear-gradient(135deg,#4ade80,#22d3ee)',
    '郝立波': 'linear-gradient(135deg,#fb923c,#f59e0b)',
    '邓蓉': 'linear-gradient(135deg,#c084fc,#a855f7)',
    '罗婧': 'linear-gradient(135deg,#34d399,#059669)',
    '莫长君': 'linear-gradient(135deg,#94a3b8,#64748b)',
    '李治能': 'linear-gradient(135deg,#60a5fa,#3b82f6)',
}

CSS = r'''
  @import url('https://fonts.googleapis.com/css2?family=Noto+Sans+SC:wght@300;400;500;700;900&display=swap');
  * { margin: 0; padding: 0; box-sizing: border-box; }
  body {
    font-family: 'Noto Sans SC', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
    background: linear-gradient(135deg, #0f0c29 0%, #302b63 50%, #24243e 100%);
    color: #e8e8e8;
    min-height: 100vh;
    padding: 40px 20px;
  }
  .container { max-width: 1100px; margin: 0 auto; }
  .header {
    text-align: center;
    padding: 50px 40px;
    background: linear-gradient(135deg, rgba(102,126,234,0.3), rgba(118,75,162,0.3));
    border-radius: 24px;
    border: 1px solid rgba(255,255,255,0.08);
    backdrop-filter: blur(10px);
    margin-bottom: 32px;
    position: relative;
    overflow: hidden;
  }
  .header::before {
    content: '';
    position: absolute;
    top: -50%;
    left: -50%;
    width: 200%;
    height: 200%;
    background: radial-gradient(circle at 30% 40%, rgba(102,126,234,0.15), transparent 60%);
    animation: float 8s ease-in-out infinite;
  }
  @keyframes float {
    0%, 100% { transform: translateY(0) rotate(0deg); }
    50% { transform: translateY(-20px) rotate(2deg); }
  }
  .header h1 {
    font-size: 36px;
    font-weight: 900;
    background: linear-gradient(135deg, #667eea, #a78bfa, #f093fb);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
    position: relative;
    letter-spacing: 2px;
  }
  .header .subtitle {
    font-size: 16px;
    color: rgba(255,255,255,0.6);
    margin-top: 8px;
    position: relative;
  }
  .header .tag {
    display: inline-block;
    margin-top: 16px;
    padding: 6px 20px;
    background: rgba(102,126,234,0.2);
    border: 1px solid rgba(102,126,234,0.3);
    border-radius: 20px;
    font-size: 13px;
    color: #a78bfa;
    position: relative;
  }
  .kpi-row {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(180px, 1fr));
    gap: 16px;
    margin-bottom: 32px;
  }
  .kpi-card {
    background: rgba(255,255,255,0.04);
    border: 1px solid rgba(255,255,255,0.08);
    border-radius: 16px;
    padding: 24px;
    text-align: center;
    backdrop-filter: blur(8px);
    transition: transform 0.3s;
  }
  .kpi-card:hover { transform: translateY(-4px); box-shadow: 0 12px 40px rgba(102,126,234,0.2); }
  .kpi-card .number {
    font-size: 42px;
    font-weight: 900;
    background: linear-gradient(135deg, #667eea, #f093fb);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
  }
  .kpi-card .label { font-size: 13px; color: rgba(255,255,255,0.5); margin-top: 4px; }
  .section {
    background: rgba(255,255,255,0.03);
    border: 1px solid rgba(255,255,255,0.06);
    border-radius: 20px;
    padding: 32px;
    margin-bottom: 24px;
    backdrop-filter: blur(8px);
  }
  .section-title {
    font-size: 22px;
    font-weight: 700;
    margin-bottom: 20px;
    display: flex;
    align-items: center;
    gap: 10px;
  }
  .section-title .icon {
    width: 32px;
    height: 32px;
    border-radius: 10px;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 16px;
  }
  .compare-table { width: 100%; border-collapse: collapse; font-size: 14px; }
  .compare-table th {
    padding: 12px 16px;
    text-align: center;
    background: rgba(102,126,234,0.15);
    border-bottom: 2px solid rgba(102,126,234,0.3);
    color: #a78bfa;
    font-weight: 600;
    font-size: 13px;
    text-transform: uppercase;
    letter-spacing: 1px;
  }
  .compare-table th:first-child { text-align: left; border-radius: 10px 0 0 0; }
  .compare-table th:last-child { border-radius: 0 10px 0 0; }
  .compare-table td {
    padding: 12px 16px;
    text-align: center;
    border-bottom: 1px solid rgba(255,255,255,0.05);
  }
  .compare-table td:first-child { text-align: left; font-weight: 600; color: #e0e0e0; }
  .compare-table tr:hover td { background: rgba(102,126,234,0.05); }
  .trend-up { color: #4ade80; font-weight: 700; }
  .trend-down { color: #f87171; font-weight: 700; }
  .trend-flat { color: #94a3b8; }
  .bar-chart { display: flex; flex-direction: column; gap: 12px; margin-top: 16px; }
  .bar-row { display: flex; align-items: center; gap: 12px; }
  .bar-label { width: 70px; font-size: 13px; font-weight: 500; text-align: right; flex-shrink: 0; }
  .bar-track {
    flex: 1;
    height: 28px;
    background: rgba(255,255,255,0.04);
    border-radius: 14px;
    overflow: hidden;
    position: relative;
  }
  .bar-fill {
    height: 100%;
    border-radius: 14px;
    transition: width 1s ease;
    display: flex;
    align-items: center;
    padding-left: 12px;
    font-size: 12px;
    font-weight: 700;
    color: #fff;
  }
  .bar-w1 { background: linear-gradient(90deg, #667eea, #764ba2); }
  .bar-w2 { background: linear-gradient(90deg, #f093fb, #f5576c); }
  .bar-w3 { background: linear-gradient(90deg, #4ade80, #22d3ee); }
  .legend { display: flex; gap: 20px; justify-content: center; margin-top: 16px; font-size: 12px; }
  .legend-item { display: flex; align-items: center; gap: 6px; }
  .legend-dot { width: 10px; height: 10px; border-radius: 50%; }
  .person-grid {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(320px, 1fr));
    gap: 16px;
  }
  .person-card {
    background: rgba(255,255,255,0.03);
    border: 1px solid rgba(255,255,255,0.06);
    border-radius: 16px;
    padding: 24px;
    transition: transform 0.3s;
  }
  .person-card:hover { transform: translateY(-3px); box-shadow: 0 8px 30px rgba(102,126,234,0.15); }
  .person-header { display: flex; align-items: center; gap: 12px; margin-bottom: 16px; }
  .avatar {
    width: 44px; height: 44px; border-radius: 14px;
    display: flex; align-items: center; justify-content: center;
    font-size: 18px; font-weight: 700; color: #fff; flex-shrink: 0;
  }
  .person-name { font-size: 16px; font-weight: 700; }
  .person-role { font-size: 12px; color: rgba(255,255,255,0.4); }
  .person-stats { display: flex; gap: 8px; flex-wrap: wrap; margin-bottom: 14px; }
  .stat-badge { padding: 4px 10px; border-radius: 8px; font-size: 11px; font-weight: 500; }
  .badge-blue { background: rgba(102,126,234,0.15); color: #818cf8; }
  .badge-green { background: rgba(74,222,128,0.15); color: #4ade80; }
  .badge-purple { background: rgba(167,139,250,0.15); color: #a78bfa; }
  .badge-orange { background: rgba(251,146,60,0.15); color: #fb923c; }
  .achievement-list { list-style: none; padding: 0; }
  .achievement-list li {
    padding: 8px 0;
    font-size: 13px;
    color: rgba(255,255,255,0.7);
    border-bottom: 1px solid rgba(255,255,255,0.04);
    line-height: 1.5;
    position: relative;
    padding-left: 16px;
  }
  .achievement-list li::before { content: '▸'; position: absolute; left: 0; color: #667eea; }
  .category-row {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(150px, 1fr));
    gap: 12px;
    margin-top: 16px;
  }
  .cat-item {
    text-align: center;
    padding: 16px;
    background: rgba(255,255,255,0.03);
    border-radius: 12px;
    border: 1px solid rgba(255,255,255,0.05);
  }
  .cat-item .cat-num { font-size: 28px; font-weight: 900; }
  .cat-item .cat-label { font-size: 12px; color: rgba(255,255,255,0.5); margin-top: 4px; }
  .summary-box {
    background: linear-gradient(135deg, rgba(102,126,234,0.1), rgba(118,75,162,0.1));
    border: 1px solid rgba(102,126,234,0.2);
    border-radius: 16px;
    padding: 28px;
    margin-bottom: 24px;
  }
  .summary-box h3 { font-size: 16px; font-weight: 700; color: #a78bfa; margin-bottom: 12px; }
  .summary-box p { font-size: 14px; line-height: 1.8; color: rgba(255,255,255,0.75); }
  .summary-box ul { list-style: none; padding: 0; }
  .summary-box ul li {
    padding: 6px 0;
    font-size: 14px;
    line-height: 1.6;
    color: rgba(255,255,255,0.75);
    padding-left: 20px;
    position: relative;
  }
  .summary-box ul li::before { content: '✦'; position: absolute; left: 0; color: #667eea; }
  .footer { text-align: center; padding: 24px; font-size: 12px; color: rgba(255,255,255,0.3); }
  .insight-box {
    margin-top: 16px;
    padding: 14px 18px;
    background: rgba(74,222,128,0.08);
    border-radius: 12px;
    border: 1px solid rgba(74,222,128,0.15);
  }
  .insight-box .title { color: #4ade80; font-weight: 600; font-size: 13px; }
  .insight-box .text { font-size: 13px; color: rgba(255,255,255,0.65); margin-top: 6px; line-height: 1.6; }
  @media (max-width: 640px) {
    .header h1 { font-size: 24px; }
    .kpi-row { grid-template-columns: repeat(2, 1fr); }
    .person-grid { grid-template-columns: 1fr; }
    .section { padding: 20px; }
  }
'''

def main():
    print(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] 开始生成GERD详细周报HTML")

    token = get_access_token()
    all_records = read_all_records(token)
    required_ids = read_required_reporters(token)
    print(f"总记录: {len(all_records)}, 需汇报: {len(required_ids)}人")

    weeks = get_week_ranges()
    w3_start_ms = int(weeks['w3'][0].timestamp() * 1000)
    w3_end_ms = int(weeks['w3'][1].timestamp() * 1000)
    w2_start_ms = int(weeks['w2'][0].timestamp() * 1000)
    w2_end_ms = int(weeks['w2'][1].timestamp() * 1000)
    w1_start_ms = int(weeks['w1'][0].timestamp() * 1000)
    w1_end_ms = int(weeks['w1'][1].timestamp() * 1000)

    w3_recs = filter_records(all_records, w3_start_ms, w3_end_ms)
    w2_recs = filter_records(all_records, w2_start_ms, w2_end_ms)
    w1_recs = filter_records(all_records, w1_start_ms, w1_end_ms)

    print(f"W3(6/9-15): {len(w3_recs)}条 | W2(6/16-22): {len(w2_recs)}条 | W1(6/23-29): {len(w1_recs)}条")

    def analyze(recs):
        stats = {}
        for r in recs:
            name = r['name']
            if name not in stats:
                stats[name] = {'days': set(), 'ach': [], 'pend': [], 'items': [], 'domains': {}}
            stats[name]['days'].add(r['date'])
            items = extract_items(r['summary'])
            for item in items:
                cat = classify(item)
                if cat is None: continue
                if cat in ('pending', 'problem'):
                    stats[name]['pend'].append((r['date'], item))
                elif cat == 'achievement':
                    stats[name]['ach'].append((r['date'], item))
                    stats[name]['items'].append(item)
                    d = classify_domain(item)
                    stats[name]['domains'][d] = stats[name]['domains'].get(d, 0) + 1
        return stats

    w3_stats = analyze(w3_recs)
    w2_stats = analyze(w2_recs)
    w1_stats = analyze(w1_recs)
    all_stats = analyze(w3_recs + w2_recs + w1_recs)

    # 汇总指标
    def total_ach(st):
        return sum(len(v['ach']) for v in st.values())
    def total_pend(st):
        return sum(len(v['pend']) for v in st.values())
    def total_records(st):
        return sum(len(v['days']) for v in st.values())
    def submit_count(st):
        return len(st)

    t3_ach = total_ach(w3_stats)
    t2_ach = total_ach(w2_stats)
    t1_ach = total_ach(w1_stats)
    t3_rec = len(w3_recs)
    t2_rec = len(w2_recs)
    t1_rec = len(w1_recs)
    t3_pend = total_pend(w3_stats)
    t2_pend = total_pend(w2_stats)
    t1_pend = total_pend(w1_stats)
    total_records_all = t3_rec + t2_rec + t1_rec
    total_ach_all = t3_ach + t2_ach + t1_ach
    unique_people = len(set(list(w3_stats.keys()) + list(w2_stats.keys()) + list(w1_stats.keys())))

    # 各周人均提交天数
    def avg_days(st):
        if not st: return 0
        return sum(len(v['days']) for v in st.values()) / len(st)

    # 领域汇总
    all_domains = {}
    for stats in [w3_stats, w2_stats, w1_stats]:
        for name, s in stats.items():
            for d, c in s['domains'].items():
                if d not in all_domains:
                    all_domains[d] = {'count': 0, 'people': set()}
                all_domains[d]['count'] += c
                all_domains[d]['people'].add(name)

    # 环比
    def trend(val, prev):
        if prev == 0: return '<span class="trend-flat">-</span>'
        ch = (val - prev) / prev * 100
        if ch > 0: return f'<span class="trend-up">+{ch:.1f}%</span>'
        elif ch < 0: return f'<span class="trend-down">{ch:.1f}%</span>'
        else: return '<span class="trend-flat">持平</span>'

    # 日期标签
    w3_label = '6/9-6/15'
    w2_label = '6/16-6/22'
    w1_label = '6/23-6/29'

    # === 构建HTML ===
    html_parts = []

    # Header
    html_parts.append(f'''<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>GERD 周报 | {w3_label} 至 {w1_label}</title>
<style>{CSS}</style>
</head>
<body>
<div class="container">

  <div class="header">
    <h1>📊 GERD 三周分析报告</h1>
    <div class="subtitle">2026年6月9日 — 2026年6月29日 · 集团效率改革部</div>
    <div class="tag">数据来源：GERD智能日报1.0 · 共{total_records_all}条记录</div>
  </div>

  <!-- KPI -->
  <div class="kpi-row">
    <div class="kpi-card">
      <div class="number">{total_records_all}</div>
      <div class="label">总日报记录</div>
    </div>
    <div class="kpi-card">
      <div class="number">{total_ach_all}</div>
      <div class="label">总成果数</div>
    </div>
    <div class="kpi-card">
      <div class="number">{unique_people}</div>
      <div class="label">汇报人数</div>
    </div>
    <div class="kpi-card">
      <div class="number">{t3_rec}</div>
      <div class="label">第一周 ({w3_label})</div>
    </div>
    <div class="kpi-card">
      <div class="number">{t2_rec}</div>
      <div class="label">第二周 ({w2_label})</div>
    </div>
    <div class="kpi-card">
      <div class="number">{t1_rec}</div>
      <div class="label">本周 ({w1_label})</div>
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
          <th>第一周 ({w3_label})</th>
          <th>第二周 ({w2_label})</th>
          <th>本周 ({w1_label})</th>
          <th>周环比</th>
        </tr>
      </thead>
      <tbody>
        <tr>
          <td>日报记录总数</td>
          <td>{t3_rec}</td>
          <td>{t2_rec}</td>
          <td>{t1_rec}</td>
          <td>{trend(t1_rec, t2_rec)}</td>
        </tr>
        <tr>
          <td>成果总数</td>
          <td>{t3_ach}</td>
          <td>{t2_ach}</td>
          <td>{t1_ach}</td>
          <td>{trend(t1_ach, t2_ach)}</td>
        </tr>
        <tr>
          <td>汇报人数</td>
          <td>{submit_count(w3_stats)}</td>
          <td>{submit_count(w2_stats)}</td>
          <td>{submit_count(w1_stats)}</td>
          <td>{trend(submit_count(w1_stats), submit_count(w2_stats))}</td>
        </tr>
        <tr>
          <td>人均提交天数</td>
          <td>{avg_days(w3_stats):.1f}</td>
          <td>{avg_days(w2_stats):.1f}</td>
          <td>{avg_days(w1_stats):.1f}</td>
          <td>{trend(avg_days(w1_stats), avg_days(w2_stats))}</td>
        </tr>
        <tr>
          <td>待办/卡点</td>
          <td>{t3_pend}</td>
          <td>{t2_pend}</td>
          <td>{t1_pend}</td>
          <td>{trend(t1_pend, t2_pend)}</td>
        </tr>
      </tbody>
    </table>

    <div class="insight-box">
      <span class="title">💡 关键发现</span>
      <p class="text">
        三周数据表明，团队持续围绕<strong>数据自动化</strong>和<strong>AI工具落地</strong>两大核心方向推进。
        本周（6/23-6/29）成果数{'上升' if t1_ach > t2_ach else '略有下降'}，说明团队进入{'深入执行' if t1_ach > t2_ach else '阶段性总结'}阶段。
        人均提交天数保持{'稳定' if abs(avg_days(w1_stats) - avg_days(w2_stats)) < 0.5 else '波动'}，
        汇报纪律整体良好。
      </p>
    </div>
  </div>

  <!-- 人均提交对比 -->
  <div class="section">
    <div class="section-title">
      <div class="icon" style="background:rgba(240,147,251,0.2);">👥</div>
      人均提交天数对比
    </div>
    <div class="bar-chart">''')

    # 所有人员
    all_people = sorted(set(list(w3_stats.keys()) + list(w2_stats.keys()) + list(w1_stats.keys())),
                        key=lambda p: (
                            len(w1_stats.get(p, {}).get('days', set())) +
                            len(w2_stats.get(p, {}).get('days', set())) +
                            len(w3_stats.get(p, {}).get('days', set()))
                        ), reverse=True)

    max_days = max((len(w3_stats.get(p, {}).get('days', set())) +
                    len(w2_stats.get(p, {}).get('days', set())) +
                    len(w1_stats.get(p, {}).get('days', set()))) for p in all_people) if all_people else 1

    for name in all_people:
        d3 = len(w3_stats.get(name, {}).get('days', set()))
        d2 = len(w2_stats.get(name, {}).get('days', set()))
        d1 = len(w1_stats.get(name, {}).get('days', set()))
        total_d = d3 + d2 + d1
        w1_pct = (d1 / 7 * 100) if d1 else 0
        w2_pct = (d2 / 7 * 100) if d2 else 0
        w3_pct = (d3 / 7 * 100) if d3 else 0

        html_parts.append(f'''
      <div class="bar-row">
        <div class="bar-label">{name}</div>
        <div class="bar-track"><div class="bar-fill bar-w3" style="width:{w3_pct}%;">{d3}天</div></div>
        <div class="bar-track"><div class="bar-fill bar-w2" style="width:{w2_pct}%;">{d2}天</div></div>
        <div class="bar-track"><div class="bar-fill bar-w1" style="width:{w1_pct}%;">{d1}天</div></div>
      </div>''')

    html_parts.append('''
    </div>
    <div class="legend">
      <div class="legend-item"><div class="legend-dot" style="background:linear-gradient(90deg,#4ade80,#22d3ee);"></div> 第一周 (6/9-15)</div>
      <div class="legend-item"><div class="legend-dot" style="background:linear-gradient(90deg,#f093fb,#f5576c);"></div> 第二周 (6/16-22)</div>
      <div class="legend-item"><div class="legend-dot" style="background:linear-gradient(90deg,#667eea,#764ba2);"></div> 本周 (6/23-29)</div>
    </div>
  </div>

  <!-- 个人周报详情 -->
  <div class="section">
    <div class="section-title">
      <div class="icon" style="background:rgba(74,222,128,0.2);">🏆</div>
      个人周报详情
    </div>
    <div class="person-grid">''')

    # 按总成果排序
    sorted_people = sorted(all_people, key=lambda p: (
        len(w1_stats.get(p, {}).get('ach', [])) +
        len(w2_stats.get(p, {}).get('ach', [])) +
        len(w3_stats.get(p, {}).get('ach', []))
    ), reverse=True)

    for name in sorted_people:
        role = ROLES.get(name, '')
        avatar_bg = AVATARS.get(name, 'linear-gradient(135deg,#888,#666)')
        initial = name[0]

        s1 = w1_stats.get(name, {})
        s2 = w2_stats.get(name, {})
        s3 = w3_stats.get(name, {})

        d1 = len(s1.get('days', set()))
        d2 = len(s2.get('days', set()))
        d3 = len(s3.get('days', set()))
        total_d = d1 + d2 + d3

        a1 = len(s1.get('ach', []))
        a2 = len(s2.get('ach', []))
        a3 = len(s3.get('ach', []))
        total_a = a1 + a2 + a3

        # 主要领域
        all_d = {}
        for s in [s1, s2, s3]:
            for d, c in s.get('domains', {}).items():
                all_d[d] = all_d.get(d, 0) + c
        top_domain = max(all_d.items(), key=lambda x: x[1])[0] if all_d else ''

        # 成果列表：本周优先，然后上周
        items_w1 = [i for _, i in s1.get('ach', [])]
        items_w2 = [i for _, i in s2.get('ach', [])]
        items_w3 = [i for _, i in s3.get('ach', [])]
        recent_items = items_w1[:5] + items_w2[:3] + items_w3[:2]

        items_html = ''
        for item in recent_items[:10]:
            items_html += f'<li>{truncate(item, 100)}</li>'

        badges = f'<span class="stat-badge badge-blue">{total_d}天汇报</span>'
        if total_a > 0:
            badges += f'<span class="stat-badge badge-green">{total_a}项成果</span>'
        if top_domain:
            badges += f'<span class="stat-badge badge-purple">{top_domain}</span>'

        html_parts.append(f'''
      <div class="person-card">
        <div class="person-header">
          <div class="avatar" style="background:{avatar_bg};">{initial}</div>
          <div>
            <div class="person-name">{name}</div>
            <div class="person-role">{role}</div>
          </div>
        </div>
        <div class="person-stats">
          {badges}
        </div>
        <ul class="achievement-list">
          {items_html}
        </ul>
      </div>''')

    html_parts.append('''
    </div>
  </div>

  <!-- 业务领域分布 -->
  <div class="section">
    <div class="section-title">
      <div class="icon" style="background:rgba(251,146,60,0.2);">🎯</div>
      三周业务领域分布
    </div>
    <div class="category-row">''')

    domain_order = ['📊 数据自动化', '📋 日报体系', '📝 行政制度', '📑 智能表格', '📅 工作计划', '💼 其他业务']
    colors = {'📊 数据自动化': '#667eea', '📋 日报体系': '#4ade80', '📝 行政制度': '#fb923c', '📑 智能表格': '#a78bfa', '📅 工作计划': '#f093fb', '💼 其他业务': '#94a3b8'}
    for d in domain_order:
        if d in all_domains:
            info = all_domains[d]
            html_parts.append(f'''
      <div class="cat-item">
        <div class="cat-num" style="color:{colors.get(d, '#667eea')};">{info['count']}</div>
        <div class="cat-label">{d}</div>
        <div style="font-size:11px;color:rgba(255,255,255,0.4);margin-top:2px;">{len(info['people'])}人</div>
      </div>''')

    html_parts.append('''
    </div>
    <div class="insight-box">
      <span class="title">📊 数据解读</span>
      <p class="text">
''')
    # 自动生成解读
    top_d = max(all_domains.items(), key=lambda x: x[1]['count']) if all_domains else None
    if top_d:
        html_parts.append(f'        <strong>{top_d[0]}</strong>是本周最活跃领域（{top_d[1]["count"]}项成果，{len(top_d[1]["people"])}人参与），说明团队在此方向投入最多精力。\n')

    html_parts.append('''
      </p>
    </div>
  </div>

  <!-- 总结与展望 -->
  <div class="summary-box">
    <h3>📝 三周总结与展望</h3>
    <p>
      过去三周（6/9-6/29），团队围绕<strong>数据自动化</strong>、<strong>AI工具落地</strong>、<strong>管理规范化</strong>持续推进。
    </p>
    <ul>''')

    # 自动提取各领域重点成果
    domain_highlights = {}
    for name, s in all_stats.items():
        for date, item in s.get('ach', []):
            d = classify_domain(item)
            if d not in domain_highlights:
                domain_highlights[d] = []
            if len(domain_highlights[d]) < 2:
                domain_highlights[d].append((name, item))

    for d in domain_order:
        if d in domain_highlights:
            items = domain_highlights[d]
            html_parts.append(f'<li><strong>{d}</strong>：')
            parts_list = []
            for name, item in items:
                parts_list.append(f'{name} — {truncate(item, 80)}')
            html_parts.append('；'.join(parts_list) + '</li>\n')

    html_parts.append(f'''
      <li><strong>待跟进事项</strong>：持续跟进各周未完成事项，确保重点项目按时交付</li>
    </ul>
  </div>

  <div class="footer">
    <p>📊 本报告由 GERD智能日报1.0 数据自动生成 · {datetime.now().strftime('%Y年%m月%d日')}</p>
    <p>数据覆盖：6月9日 - 6月29日 · 共{total_records_all}条日报记录 · {unique_people}名成员 · {total_ach_all}项成果</p>
  </div>

</div>
</body>
</html>''')

    html_content = '\n'.join(html_parts)

    filename = f"GERD周报_20260609-20260629_详细版.html"
    filepath = f"/root/.openclaw/workspace/{filename}"
    with open(filepath, 'w', encoding='utf-8') as f:
        f.write(html_content)

    print(f"\n✅ 详细HTML周报已生成: {filepath}")
    print(f"文件大小: {len(html_content)} 字符 ({len(html_content.encode('utf-8'))/1024:.1f} KB)")

if __name__ == "__main__":
    main()
