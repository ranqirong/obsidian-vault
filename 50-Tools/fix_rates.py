import re

# 读取最终报告
with open('/root/.openclaw/workspace/述职报告_2026年5月_冉启荣_完整版_最终.html', 'r', encoding='utf-8') as f:
    content = f.read()

print("=== 修正比率指标 ===")

# 1. 修正IM 1分钟响应率
content = content.replace(
    '<div class="annual-current" style="color:#FF7070;">28.94%</div>',
    '<div class="annual-current" style="color:#FF7070;">41.16%</div>'
)
content = content.replace(
    '<div class="progress-bar-fill" style="width:57.88%;background:#FF7070;"></div>\n      </div>\n      <div class="pct-text pct-low">完成率 57.88% · 距目标差21.06pt</div>',
    '<div class="progress-bar-fill" style="width:82.32%;background:#FF7070;"></div>\n      </div>\n      <div class="pct-text pct-warn">完成率 82.32% · 距目标差8.84pt</div>'
)

# 2. 修正虚拟号接听率
content = content.replace(
    '<div class="annual-current" style="color:#00C8A8;">69.92%</div>',
    '<div class="annual-current" style="color:#00C8A8;">76.05%</div>'
)

# 3. 修正Chart.js - IM响应率
content = content.replace(
    "makeChart('chart_im', [37.01, 31.48, 36.82, 39.59, 28.94], '#FF7070', '%');",
    "makeChart('chart_im', [37.01, 31.48, 36.82, 39.59, 41.16], '#FF7070', '%');"
)

# 4. 修正Chart.js - 虚拟号接听率
content = content.replace(
    "makeChart('chart_phone', [74.64, 74.19, 75.61, 75.45, 69.92], '#00C8A8', '%');",
    "makeChart('chart_phone', [74.64, 74.19, 75.61, 75.45, 76.05], '#00C8A8', '%');"
)

# 5. 修正核心运营指标 - IM响应率
content = content.replace(
    '''    <div class="kpi-card">
      <div class="kpi-label">🔔 IM 1分钟响应率</div>
      <div class="kpi-val">28.94%</div>
      <div class="kpi-trend">
        <span class="kpi-delta trend-down-bad">▼ 1月 37.01% (-8.07pt)</span>''',
    '''    <div class="kpi-card">
      <div class="kpi-label">🔔 IM 1分钟响应率</div>
      <div class="kpi-val">41.16%</div>
      <div class="kpi-trend">
        <span class="kpi-delta trend-up-good">▲ 1月 37.01% (+4.15pt)</span>'''
)

# 6. 修正核心运营指标 - 虚拟号接听率
content = content.replace(
    '''    <div class="kpi-card">
      <div class="kpi-label">📞 虚拟号接听率</div>
      <div class="kpi-val">69.92%</div>
      <div class="kpi-trend">
        <span class="kpi-delta trend-down-bad">▼ 1月 74.64% (-4.72pt)</span>''',
    '''    <div class="kpi-card">
      <div class="kpi-label">📞 虚拟号接听率</div>
      <div class="kpi-val">76.05%</div>
      <div class="kpi-trend">
        <span class="kpi-delta trend-up-good">▲ 1月 74.64% (+1.41pt)</span>'''
)

print("✓ IM响应率和虚拟号接听率已修正")

# 保存
with open('/root/.openclaw/workspace/述职报告_2026年5月_冉启荣_完整版_修正 rates.html', 'w', encoding='utf-8') as f:
    f.write(content)

print(f"\n=== 修正完成 ===")
print(f"文件: 述职报告_2026年5月_冉启荣_完整版_修正 rates.html")
print(f"\n正确数据:")
print(f"IM 1分钟响应率: 41.16% (分子之和/分母之和)")
print(f"虚拟号接听率: 76.05% (分子之和/分母之和)")
print(f"业主绑定率: 待确认计算方式")
