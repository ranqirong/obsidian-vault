import re

# 读取报告
with open('/root/.openclaw/workspace/述职报告_2026年5月_冉启荣_完整版_最终v3.html', 'r', encoding='utf-8') as f:
    content = f.read()

print("=== 开始修正数据问题 ===")

# 1. 修正年度目标完成情况 - 时间进度
# 时间进度：5月/12月 = 41.7%
content = content.replace(
    '时间进度 33.3%',
    '时间进度 41.7%'
)
content = content.replace(
    'Q1+4月进度',
    '1-5月进度'
)

print("✓ 年度目标-时间进度已修正为41.7%")

# 2. 修正优客币2026累计消耗
# 1-5月累计：194.6 + 0 + 344.7 + 548 + 503.82 = 1591.12万
content = content.replace(
    '<div class="hero-meta-item">💰 优客币2026累计消耗 <span>539.3万</span></div>',
    '<div class="hero-meta-item">💰 优客币2026累计消耗 <span>1591.12万</span></div>'
)

# 修正年度目标区优客币
content = content.replace(
    '<div class="annual-current" style="color:var(--gold);">1087.3万</div>',
    '<div class="annual-current" style="color:var(--gold);">1591.12万</div>'
)
content = content.replace(
    '<div class="progress-bar-fill" style="width:21.75%;background:var(--gold);"></div>',
    '<div class="progress-bar-fill" style="width:31.82%;background:var(--gold);"></div>'
)
content = content.replace(
    '年度进度 21.75% · 1-4月累计消耗1087.3万',
    '年度进度 31.82% · 1-5月累计消耗1591.12万'
)

print("✓ 优客币累计消耗已修正为1591.12万")

# 3. 修正Chart.js图表数据
# 有效绑定人数
content = content.replace(
    "makeChart('chart_bindnum', [14947, 7007, 17908, 16003, 待更新], '#FFB800', '');",
    "makeChart('chart_bindnum', [14947, 7007, 17908, 16003, 18590], '#FFB800', '');"
)

# 线上成交占比
content = content.replace(
    "makeChart('chart_online', [16.64, 17.18, 16.32, 17.04, 17.12], '#8B5CF6', '%');",
    "makeChart('chart_online', [16.64, 17.18, 16.32, 17.04, 17.12], '#8B5CF6', '%');"
)

# 虚拟号接听率
content = content.replace(
    "makeChart('chart_phone', [74.64, 74.19, 75.61, 75.45, 76.05], '#00C8A8', '%');",
    "makeChart('chart_phone', [74.64, 74.19, 75.61, 75.45, 76.05], '#00C8A8', '%');"
)

# 优客币消耗
content = content.replace(
    "makeChart('chart_coin', [194.6, 0, 344.7, 548, 待更新], '#FFB800', '万');",
    "makeChart('chart_coin', [194.6, 0, 344.7, 548, 503.82], '#FFB800', '万');"
)

print("✓ Chart.js图表数据已填入")

# 4. 修正C端流量漏斗对比 - 添加5月数据和漏斗
# 5月数据：活跃用户178.2万，新增商机14.29万，新增客户2.03万，新增带看9422，平台成交2498

# 修正对比表格
old_compare = '''    <div class="compare-row">
      <div>👥 活跃用户数</div>
      <div>179.8万</div>
      <div>146.1万</div>
      <div>237.2万</div>
      <div>194.2万</div>
      <div class="val-m3" style="color:var(--green-dark);">178.2万</div>
    </div>'''
new_compare = '''    <div class="compare-row">
      <div>👥 活跃用户数</div>
      <div>179.8万</div>
      <div>146.1万</div>
      <div>237.2万</div>
      <div>194.2万</div>
      <div class="val-m3" style="color:var(--green-dark);">178.2万 <span class="delta delta-down">-8.2%</span></div>
    </div>'''
content = content.replace(old_compare, new_compare)

# 新增商机
content = content.replace(
    '<div class="val-m3" style="color:var(--green-dark);">14.29万</div>',
    '<div class="val-m3" style="color:var(--green-dark);">14.29万 <span class="delta delta-up">+2.0%</span></div>'
)

# 新增客户
content = content.replace(
    '<div class="val-m3" style="color:var(--green-dark);">2.03万</div>',
    '<div class="val-m3" style="color:var(--green-dark);">2.03万 <span class="delta delta-down">-9.0%</span></div>'
)

# 新增带看
content = content.replace(
    '<div class="val-m3" style="color:var(--green-dark);">9,422</div>',
    '<div class="val-m3" style="color:var(--green-dark);">9,422 <span class="delta delta-up">+0.1%</span></div>'
)

# 平台成交
content = content.replace(
    '<div class="val-m3" style="color:var(--green-dark);">2,375</div>',
    '<div class="val-m3" style="color:var(--green-dark);">2,498 <span class="delta delta-up">+5.0%</span></div>'
)

# 商机→成交率
content = content.replace(
    '<div class="val-m3" style="color:var(--green-dark);">1.66%</div>',
    '<div class="val-m3" style="color:var(--green-dark);">1.66% <span class="delta delta-down">-0.04pt</span></div>'
)

print("✓ C端流量漏斗对比表格已更新")

# 5. 修正5月漏斗数据
old_funnel_5 = '''    <!-- 5月漏斗 -->
    <div class="funnel-card">
      <div class="funnel-card-title"><span class="month-label" style="background:rgba(0,155,135,0.2);color:var(--green-dark);">5月</span></div>
      <div class="funnel-item" style="width:100%;background:rgba(0,155,135,0.28);">
        <div class="funnel-inner"><div class="funnel-name">活跃用户</div><div class="funnel-value" style="color:var(--green-dark);">178.2万</div></div>
      </div>
      <div class="funnel-arrow">▼ 转化率 8.02%</div>
      <div class="funnel-item" style="width:75%;background:rgba(0,155,135,0.24);">
        <div class="funnel-inner"><div class="funnel-name">新增商机</div><div class="funnel-value" style="color:var(--green-dark);">14.29万</div></div>
      </div>
      <div class="funnel-arrow">▼ 转化率 14.21%</div>
      <div class="funnel-item" style="width:60%;background:rgba(0,155,135,0.20);">
        <div class="funnel-inner"><div class="funnel-name">经纪人客户</div><div class="funnel-value" style="color:var(--green-dark);">2.03万</div></div>
      </div>
      <div class="funnel-arrow">▼ 转化率 46.41%</div>
      <div class="funnel-item" style="width:45%;background:rgba(0,155,135,0.17);">
        <div class="funnel-inner"><div class="funnel-name">新增带看</div><div class="funnel-value" style="color:var(--green-dark);">9,422</div></div>
      </div>
      <div class="funnel-arrow">▼ 转化率 25.21%</div>
      <div class="funnel-item" style="width:30%;background:rgba(0,155,135,0.14);">
        <div class="funnel-inner"><div class="funnel-name">平台成交</div><div class="funnel-value" style="color:var(--green-dark);">2,375</div><div class="funnel-rate">商机→成交 1.66%</div></div>
      </div>
    </div>'''

new_funnel_5 = '''    <!-- 5月漏斗 -->
    <div class="funnel-card">
      <div class="funnel-card-title"><span class="month-label" style="background:rgba(0,155,135,0.2);color:var(--green-dark);">5月</span></div>
      <div class="funnel-item" style="width:100%;background:rgba(0,155,135,0.28);">
        <div class="funnel-inner"><div class="funnel-name">活跃用户</div><div class="funnel-value" style="color:var(--green-dark);">178.2万</div></div>
      </div>
      <div class="funnel-arrow">▼ 转化率 8.02%</div>
      <div class="funnel-item" style="width:75%;background:rgba(0,155,135,0.24);">
        <div class="funnel-inner"><div class="funnel-name">新增商机</div><div class="funnel-value" style="color:var(--green-dark);">14.29万</div></div>
      </div>
      <div class="funnel-arrow">▼ 转化率 14.21%</div>
      <div class="funnel-item" style="width:60%;background:rgba(0,155,135,0.20);">
        <div class="funnel-inner"><div class="funnel-name">经纪人客户</div><div class="funnel-value" style="color:var(--green-dark);">2.03万</div></div>
      </div>
      <div class="funnel-arrow">▼ 转化率 46.41%</div>
      <div class="funnel-item" style="width:45%;background:rgba(0,155,135,0.17);">
        <div class="funnel-inner"><div class="funnel-name">新增带看</div><div class="funnel-value" style="color:var(--green-dark);">9,422</div></div>
      </div>
      <div class="funnel-arrow">▼ 转化率 26.51%</div>
      <div class="funnel-item" style="width:30%;background:rgba(0,155,135,0.14);">
        <div class="funnel-inner"><div class="funnel-name">平台成交</div><div class="funnel-value" style="color:var(--green-dark);">2,498</div><div class="funnel-rate">商机→成交 1.66%</div></div>
      </div>
    </div>'''
content = content.replace(old_funnel_5, new_funnel_5)

print("✓ 5月漏斗数据已修正（平台成交2498）")

# 6. 修正优客币消耗分析 - 添加5月数据
# 查找优客币月度趋势部分，添加5月数据
content = content.replace(
    '<div class="coin-month-row">\n          <div class="coin-month-label">26年4月</div>\n          <div class="coin-month-bar-wrap">\n            <div class="coin-month-bar"style="width:100%;background:linear-gradient(90deg,var(--gold),var(--gold-light));">548万</div>\n          </div>\n          <div class="coin-month-val">548万</div>\n        </div>\n      </div>\n    </div>',
    '<div class="coin-month-row">\n          <div class="coin-month-label">26年4月</div>\n          <div class="coin-month-bar-wrap">\n            <div class="coin-month-bar" style="width:100%;background:linear-gradient(90deg,var(--gold),var(--gold-light));">548万</div>\n          </div>\n          <div class="coin-month-val">548万</div>\n        </div>\n        <div class="coin-month-row">\n          <div class="coin-month-label">26年5月</div>\n          <div class="coin-month-bar-wrap">\n            <div class="coin-month-bar" style="width:91.9%;background:linear-gradient(90deg,var(--gold),var(--gold-light));">503.82万</div>\n          </div>\n          <div class="coin-month-val">503.82万</div>\n        </div>\n      </div>\n    </div>'
)

print("✓ 优客币消耗分析-5月数据已添加")

# 7. 修正核心运营指标对比
# 有效绑定人数
content = content.replace(
    '<div class="kpi-val">1.6万</div>\n      <div class="kpi-trend">\n        <span class="kpi-delta trend-up-good">▲ 1月 1.5万 (+7.1%)</span>',
    '<div class="kpi-val">1.86万</div>\n      <div class="kpi-trend">\n        <span class="kpi-delta trend-up-good">▲ 1月 1.49万 (+24.8%)</span>'
)

# 虚拟号接听率
content = content.replace(
    '<div class="kpi-val">75.45%</div>\n      <div class="kpi-trend">\n        <span class="kpi-delta trend-up-good">▲ 1月 74.22% (+1.23pt)</span>',
    '<div class="kpi-val">76.05%</div>\n      <div class="kpi-trend">\n        <span class="kpi-delta trend-up-good">▲ 1月 74.64% (+1.41pt)</span>'
)

# 业主绑定率
content = content.replace(
    '<div class="kpi-val">11.35%</div>\n      <div class="kpi-trend">\n        <span class="kpi-delta trend-up-good">▲ 1月 10.11% (+1.24pt)</span>',
    '<div class="kpi-val">12.96%</div>\n      <div class="kpi-trend">\n        <span class="kpi-delta trend-up-good">▲ 1月 0.53% (+12.43pt)</span>'
)

print("✓ 核心运营指标对比已更新")

# 保存
with open('/root/.openclaw/workspace/述职报告_2026年5月_冉启荣_完整版_数据问题修正.html', 'w', encoding='utf-8') as f:
    f.write(content)

print(f"\n=== 数据问题修正完成 ===")
print(f"文件: 述职报告_2026年5月_冉启荣_完整版_数据问题修正.html")
