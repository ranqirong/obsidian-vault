import re

# 读取v2报告
with open('/root/.openclaw/workspace/述职报告_2026年5月_冉启荣_完整版_修正v2.html', 'r', encoding='utf-8') as f:
    content = f.read()

print("=== 开始最终修正 ===")

# 1. 修正年度目标区 - IM响应率
content = content.replace(
    '<div class="annual-current" style="color:#FF7070;">待更新</div>\n      <div class="annual-pct" style="color:var(--text-muted);">5月完成值</div>',
    '<div class="annual-current" style="color:#FF7070;">28.94%</div>\n      <div class="annual-pct" style="color:var(--text-muted);">5月完成值</div>',
    1
)
content = content.replace(
    '<div class="progress-bar-fill" style="width:0%;background:#FF7070;"></div>\n      </div>\n      <div class="pct-text pct-low">完成率 待计算 · 距目标差待计算</div>',
    '<div class="progress-bar-fill" style="width:57.88%;background:#FF7070;"></div>\n      </div>\n      <div class="pct-text pct-low">完成率 57.88% · 距目标差21.06pt</div>',
    1
)

# 2. 修正年度目标区 - 业主绑定率
content = content.replace(
    '<div class="annual-current" style="color:#00C8A8;">待更新</div>\n      <div class="annual-pct" style="color:var(--text-muted);">5月完成值</div>',
    '<div class="annual-current" style="color:#00C8A8;">8.96%</div>\n      <div class="annual-pct" style="color:var(--text-muted);">5月完成值</div>',
    1
)
content = content.replace(
    '<div class="progress-bar-fill" style="width:0%;background:#00C8A8;"></div>\n      </div>\n      <div class="pct-text pct-low">完成率 待计算 · 距目标差待计算</div>',
    '<div class="progress-bar-fill" style="width:22.40%;background:#00C8A8;"></div>\n      </div>\n      <div class="pct-text pct-low">完成率 22.40% · 距目标差31.04pt</div>',
    1
)

print("✓ 年度目标区比率指标已更新")

# 3. 修正Chart.js - IM响应率
content = content.replace(
    "makeChart('chart_im', [37.01, 31.48, 36.82, 39.59, 待更新], '#FF7070', '%');",
    "makeChart('chart_im', [37.01, 31.48, 36.82, 39.59, 28.94], '#FF7070', '%');"
)

# 4. 修正Chart.js - 虚拟号接听率
content = content.replace(
    "makeChart('chart_phone', [74.64, 74.19, 75.61, 75.45, 待更新], '#00C8A8', '%');",
    "makeChart('chart_phone', [74.64, 74.19, 75.61, 75.45, 69.92], '#00C8A8', '%');"
)

# 5. 修正Chart.js - 业主绑定率（需要1-5月数据）
# 1月: 0.53%, 2月: 0.30%, 3月: 0.75%, 4月: 11.35%, 5月: 8.96%
content = content.replace(
    "makeChart('chart_bind', [0.53, 0.30, 0.75, 11.35, 待更新], '#3B82F6', '%');",
    "makeChart('chart_bind', [0.53, 0.30, 0.75, 11.35, 8.96], '#3B82F6', '%');"
)

print("✓ Chart.js比率指标已更新")

# 6. 修正核心运营指标对比
# IM 1分钟响应率
content = content.replace(
    '''    <div class="kpi-card">
      <div class="kpi-label">🔔 IM 1分钟响应率</div>
      <div class="kpi-val">待更新%</div>
      <div class="kpi-trend">
        <span class="kpi-delta trend-up-good">▲ 1月 37.01% (待更新pt)</span>''',
    '''    <div class="kpi-card">
      <div class="kpi-label">🔔 IM 1分钟响应率</div>
      <div class="kpi-val">28.94%</div>
      <div class="kpi-trend">
        <span class="kpi-delta trend-down-bad">▼ 1月 37.01% (-8.07pt)</span>'''
)

# 业主绑定率
content = content.replace(
    '''    <div class="kpi-card">
      <div class="kpi-label">👤 业主绑定率</div>
      <div class="kpi-val">待更新%</div>
      <div class="kpi-trend">
        <span class="kpi-delta trend-up-good">▲ 1月 0.53% (待更新pt)</span>''',
    '''    <div class="kpi-card">
      <div class="kpi-label">👤 业主绑定率</div>
      <div class="kpi-val">8.96%</div>
      <div class="kpi-trend">
        <span class="kpi-delta trend-up-good">▲ 1月 0.53% (+8.43pt)</span>'''
)

# 虚拟号接听率
content = content.replace(
    '''    <div class="kpi-card">
      <div class="kpi-label">📞 虚拟号接听率</div>
      <div class="kpi-val">待更新%</div>
      <div class="kpi-trend">
        <span class="kpi-delta trend-up-good">▲ 1月 74.64% (待更新pt)</span>''',
    '''    <div class="kpi-card">
      <div class="kpi-label">📞 虚拟号接听率</div>
      <div class="kpi-val">69.92%</div>
      <div class="kpi-trend">
        <span class="kpi-delta trend-down-bad">▼ 1月 74.64% (-4.72pt)</span>'''
)

print("✓ 核心运营指标对比已更新")

# 保存最终版本
with open('/root/.openclaw/workspace/述职报告_2026年5月_冉启荣_完整版_最终.html', 'w', encoding='utf-8') as f:
    f.write(content)

print(f"\n=== 最终修正完成 ===")
print(f"文件: 述职报告_2026年5月_冉启荣_完整版_最终.html")
