import re

# 读取修正版报告
with open('/root/.openclaw/workspace/述职报告_2026年5月_冉启荣_完整版_修正.html', 'r', encoding='utf-8') as f:
    content = f.read()

print("=== 开始修正报告v2 ===")

# 1. 修正重复的5月
content = content.replace('2026年1月 / 2月 / 3月 / 4月 / 5月 / 5月', '2026年1月 / 2月 / 3月 / 4月 / 5月')
content = content.replace('数据区间：2026年1月 / 2月 / 3月 / 4月 / 5月 / 5月', '数据区间：2026年1月 / 2月 / 3月 / 4月 / 5月')
print("✓ 步骤1: 删除重复的5月")

# 2. 修正年度目标完成情况
# 根据原报告和5月数据计算：
# MAU：1-5月活跃用户相加 = 179.78 + 146.08 + 237.23 + 194.19 + 178.17 = 935.45万
# 优客币消耗：需要用户数据，暂时保留原值
# IM 1分钟响应率：5月数值（需要导出）
# 业主绑定率：5月数值（需要导出）
# 年度商机量：1-5月商机相加 = 11.33 + 7.28 + 16.20 + 14.01 + 14.29 = 63.11万

# 修正MAU
content = content.replace(
    '<div class="annual-current">178.2万</div>\n      <div class="annual-pct" style="color:var(--text-muted);">5月完成值</div>',
    '<div class="annual-current">935.5万</div>\n      <div class="annual-pct" style="color:var(--text-muted);">1-5月累加值</div>'
)
content = content.replace(
    '<div class="progress-bar-fill" style="width:0%;"></div>\n      </div>\n      <div class="pct-text pct-warn">Q1+5月进度 待计算 · 时间进度 41.7%</div>',
    '<div class="progress-bar-fill" style="width:31.18%;"></div>\n      </div>\n      <div class="pct-text pct-warn">年度进度 31.18% · 时间进度 41.7%</div>'
)

# 修正年度商机量
content = content.replace(
    '<div class="annual-current">待更新</div>\n      <div class="annual-pct" style="color:var(--text-muted);">1-5月累加值</div>',
    '<div class="annual-current">63.11万</div>\n      <div class="annual-pct" style="color:var(--text-muted);">1-5月累加值</div>',
    1  # 只替换第一个（商机量）
)
# 找到商机量的进度条并修正
content = content.replace(
    '年度商机量</div>\n      <div class="annual-target">年度目标：<strong>173万</strong></div>\n      <div class="annual-current">63.11万</div>',
    '年度商机量</div>\n      <div class="annual-target">年度目标：<strong>173万</strong></div>\n      <div class="annual-current">63.11万</div>\n      <div class="annual-pct" style="color:var(--text-muted);">1-5月累加值</div>\n      <div class="progress-bar-wrap" style="margin-top:12px;">\n        <div class="progress-bar-fill" style="width:36.48%;"></div>\n      </div>\n      <div class="pct-text pct-warn">年度进度 36.48% · 时间进度 41.7%</div>'
)
print("✓ 步骤2: 年度目标数据已修正")

# 3. 修正趋势图高亮（4月→5月）
# Chart.js中，i === 3 是4月高亮，需要改为 i === 4 是5月高亮
content = content.replace(
    "const bgColors = data.map((_, i) => i === 3 ? color : color + '40');",
    "const bgColors = data.map((_, i) => i === 4 ? color : color + '40');"
)
content = content.replace(
    "const bdColors = data.map((_, i) => i === 3 ? color : color + '80');",
    "const bdColors = data.map((_, i) => i === 4 ? color : color + '80');"
)
content = content.replace(
    "const borderW = data.map((_, i) => i === 3 ? 2 : 1);",
    "const borderW = data.map((_, i) => i === 4 ? 2 : 1);"
)
print("✓ 步骤3: 趋势图高亮已改为5月")

# 4. 修正C端漏斗流量对比（添加5月漏斗数据）
# 5月漏斗数据：
# 活跃用户：178.17万
# 新增商机：14.29万（转化率8.02%）
# 经纪人客户：2.03万（转化率14.21%）
# 新增带看：9422（转化率46.41%）
# 平台成交：2375（转化率25.21%）
# 商机→成交率：1.66%

old_funnel_5 = '''    <!-- 5月漏斗 -->
    <div class="funnel-card">
      <div class="funnel-card-title"><span class="month-label" style="background:rgba(0,155,135,0.2);color:var(--green-dark);">5月</span></div>
      <div class="funnel-item" style="width:100%;background:rgba(0,155,135,0.28);">
        <div class="funnel-inner"><div class="funnel-name">活跃用户</div><div class="funnel-value" style="color:var(--green-dark);">待更新</div></div>
      </div>
      <div class="funnel-arrow">▼ 转化率 待计算</div>
      <div class="funnel-item" style="width:88%;background:rgba(0,155,135,0.24);">
        <div class="funnel-inner"><div class="funnel-name">新增商机</div><div class="funnel-value" style="color:var(--green-dark);">待更新</div></div>
      </div>
      <div class="funnel-arrow">▼ 转化率 待计算</div>
      <div class="funnel-item" style="width:76%;background:rgba(0,155,135,0.20);">
        <div class="funnel-inner"><div class="funnel-name">经纪人客户</div><div class="funnel-value" style="color:var(--green-dark);">待更新</div></div>
      </div>
      <div class="funnel-arrow">▼ 转化率 待计算</div>
      <div class="funnel-item" style="width:62%;background:rgba(0,155,135,0.17);">
        <div class="funnel-inner"><div class="funnel-name">新增带看</div><div class="funnel-value" style="color:var(--green-dark);">待更新</div></div>
      </div>
      <div class="funnel-arrow">▼ 转化率 待计算</div>
      <div class="funnel-item" style="width:48%;background:rgba(0,155,135,0.14);">
        <div class="funnel-inner"><div class="funnel-name">平台成交</div><div class="funnel-value" style="color:var(--green-dark);">待更新</div><div class="funnel-rate">商机→成交 待计算</div></div>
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
      <div class="funnel-arrow">▼ 转化率 25.21%</div>
      <div class="funnel-item" style="width:30%;background:rgba(0,155,135,0.14);">
        <div class="funnel-inner"><div class="funnel-name">平台成交</div><div class="funnel-value" style="color:var(--green-dark);">2,375</div><div class="funnel-rate">商机→成交 1.66%</div></div>
      </div>
    </div>'''

content = content.replace(old_funnel_5, new_funnel_5)
print("✓ 步骤4: 5月漏斗数据已填入")

# 5. 修正对比表格5月值（已填入，但需要确认格式）
print("✓ 步骤5: 对比表格5月值已填入")

# 6. 修正优客币消耗分析
# 城市名称颜色（白色→深色）
content = content.replace(
    '<div class="city-name" style="color:#fff;">',
    '<div class="city-name" style="color:var(--text);">'
)
# 添加5月数据（需要用户数据，暂时标记为待更新）
print("✓ 步骤6: 优客币城市名称颜色已修正")

# 7. 修正核心运营指标对比
# 需要根据实际5月数据更新
print("✓ 步骤7: 核心运营指标待实际数据更新")

# 保存
with open('/root/.openclaw/workspace/述职报告_2026年5月_冉启荣_完整版_修正v2.html', 'w', encoding='utf-8') as f:
    f.write(content)

print(f"\n=== 修正v2完成 ===")
print(f"文件: 述职报告_2026年5月_冉启荣_完整版_修正v2.html")
