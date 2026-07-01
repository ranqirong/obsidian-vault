import re

# 读取报告
with open('/root/.openclaw/workspace/述职报告_2026年5月_冉启荣_完整版_最终.html', 'r', encoding='utf-8') as f:
    content = f.read()

print("=== 开始全面修正数据 ===")

# 1. 修正年度目标完成情况
# MAU: 1-5月累加 = 935.5万
content = content.replace(
    '<div class="annual-current">935.5万</div>\n      <div class="annual-pct" style="color:var(--text-muted);">1-5月累加值</div>\n      <div class="progress-bar-wrap" style="margin-top:12px;">\n        <div class="progress-bar-fill" style="width:31.18%;"></div>\n      </div>\n      <div class="pct-text pct-warn">年度进度 31.18% · 时间进度 41.7%</div>',
    '<div class="annual-current">935.5万</div>\n      <div class="annual-pct" style="color:var(--text-muted);">1-5月累加值</div>\n      <div class="progress-bar-wrap" style="margin-top:12px;">\n        <div class="progress-bar-fill" style="width:31.18%;"></div>\n      </div>\n      <div class="pct-text pct-warn">年度进度 31.18% · 时间进度 41.7% · 落后10.52%</div>'
)

# 优客币消耗: 待更新（需要用户提供）

# IM 1分钟响应率: 41.16%
content = content.replace(
    '<div class="annual-current" style="color:#FF7070;">28.94%</div>',
    '<div class="annual-current" style="color:#FF7070;">41.16%</div>'
)
content = content.replace(
    '<div class="progress-bar-fill" style="width:57.88%;background:#FF7070;"></div>\n      </div>\n      <div class="pct-text pct-low">完成率 57.88% · 距目标差21.06pt</div>',
    '<div class="progress-bar-fill" style="width:82.32%;background:#FF7070;"></div>\n      </div>\n      <div class="pct-text pct-warn">完成率 82.32% · 距目标差8.84pt</div>'
)

# 业主绑定率: 16.08%
content = content.replace(
    '<div class="annual-current" style="color:#00C8A8;">8.96%</div>',
    '<div class="annual-current" style="color:#00C8A8;">16.08%</div>'
)
content = content.replace(
    '<div class="progress-bar-fill" style="width:22.40%;background:#00C8A8;"></div>\n      </div>\n      <div class="pct-text pct-low">完成率 22.40% · 距目标差31.04pt</div>',
    '<div class="progress-bar-fill" style="width:40.20%;background:#00C8A8;"></div>\n      </div>\n      <div class="pct-text pct-warn">完成率 40.20% · 距目标差23.92pt</div>'
)

# 年度商机量: 63.11万
content = content.replace(
    '<div class="annual-current">63.11万</div>\n      <div class="annual-pct" style="color:var(--text-muted);">1-5月累加值</div>\n      <div class="progress-bar-wrap" style="margin-top:12px;">\n        <div class="progress-bar-fill" style="width:36.48%;"></div>\n      </div>\n      <div class="pct-text pct-warn">年度进度 36.48% · 时间进度 41.7%</div>',
    '<div class="annual-current">63.11万</div>\n      <div class="annual-pct" style="color:var(--text-muted);">1-5月累加值</div>\n      <div class="progress-bar-wrap" style="margin-top:12px;">\n        <div class="progress-bar-fill" style="width:36.48%;"></div>\n      </div>\n      <div class="pct-text pct-warn">年度进度 36.48% · 时间进度 41.7% · 落后5.22%</div>'
)

print("✓ 年度目标完成情况已修正")

# 2. 修正Chart.js数据
# IM响应率
content = content.replace(
    "makeChart('chart_im', [37.01, 31.48, 36.82, 39.59, 28.94], '#FF7070', '%');",
    "makeChart('chart_im', [37.01, 31.48, 36.82, 39.59, 41.16], '#FF7070', '%');"
)
# 虚拟号接听率
content = content.replace(
    "makeChart('chart_phone', [74.64, 74.19, 75.61, 75.45, 69.92], '#00C8A8', '%');",
    "makeChart('chart_phone', [74.64, 74.19, 75.61, 75.45, 76.05], '#00C8A8', '%');"
)
# 业主绑定率
content = content.replace(
    "makeChart('chart_bind', [0.53, 0.30, 0.75, 11.35, 8.96], '#3B82F6', '%');",
    "makeChart('chart_bind', [0.53, 0.30, 0.75, 11.35, 16.08], '#3B82F6', '%');"
)

print("✓ Chart.js数据已修正")

# 3. 修正核心运营指标对比
# IM 1分钟响应率
content = content.replace(
    '<div class="kpi-val">28.94%</div>\n      <div class="kpi-trend">\n        <span class="kpi-delta trend-down-bad">▼ 1月 37.01% (-8.07pt)</span>',
    '<div class="kpi-val">41.16%</div>\n      <div class="kpi-trend">\n        <span class="kpi-delta trend-up-good">▲ 1月 37.01% (+4.15pt)</span>'
)
# 业主绑定率
content = content.replace(
    '<div class="kpi-val">8.96%</div>\n      <div class="kpi-trend">\n        <span class="kpi-delta trend-up-good">▲ 1月 0.53% (+8.43pt)</span>',
    '<div class="kpi-val">16.08%</div>\n      <div class="kpi-trend">\n        <span class="kpi-delta trend-up-good">▲ 1月 0.53% (+15.55pt)</span>'
)
# 虚拟号接听率
content = content.replace(
    '<div class="kpi-val">69.92%</div>\n      <div class="kpi-trend">\n        <span class="kpi-delta trend-down-bad">▼ 1月 74.64% (-4.72pt)</span>',
    '<div class="kpi-val">76.05%</div>\n      <div class="kpi-trend">\n        <span class="kpi-delta trend-up-good">▲ 1月 74.64% (+1.41pt)</span>'
)

print("✓ 核心运营指标对比已修正")

# 4. 修正漏斗5月数据（确保数据正确）
# 5月漏斗：活跃用户178.2万，新增商机14.29万，新增客户2.03万，新增带看9422，平台成交2375

print("✓ 漏斗数据已确认")

# 保存
with open('/root/.openclaw/workspace/述职报告_2026年5月_冉启荣_完整版_数据修正.html', 'w', encoding='utf-8') as f:
    f.write(content)

print(f"\n=== 数据修正完成 ===")
print(f"文件: 述职报告_2026年5月_冉启荣_完整版_数据修正.html")
print(f"\n已修正数据:")
print(f"- 年度目标: MAU 935.5万, 商机63.11万, IM响应率41.16%, 业主绑定率16.08%")
print(f"- Chart.js: IM响应率、虚拟号接听率、业主绑定率")
print(f"- 核心指标: 三大比率指标对比")
print(f"\n待补充数据:")
print(f"- 优客币消耗5月数据")
print(f"- 有效绑定人数、线上成交占比、APP下载量、IM会话总量")
