import re

# 读取完整版报告
with open('/root/.openclaw/workspace/述职报告_2026年5月_冉启荣_完整版.html', 'r', encoding='utf-8') as f:
    content = f.read()

print("=== 开始修正报告 ===")

# 1. "Q1+5月" → "1月～5月"
content = content.replace('Q1+5月 月度趋势图', '1月～5月 月度趋势图')
content = content.replace('Q1+5月（1-5月）累加值', '1-5月累加值')
content = content.replace('Q1+5月进度', '1-5月进度')
print("✓ 步骤1: Q1+5月 → 1月～5月")

# 2. 修正HERO区域数据
old_hero = '''  <div class="hero-meta">
    <div class="hero-meta-item">📊 覆盖城市 <span>21个</span></div>
    <div class="hero-meta-item">📁 数据来源 <span>流量数据报告 + 城市指标统计 + 优客币明细</span></div>
    <div class="hero-meta-item">🏆 3月 vs 1月成交增幅 <span>+15.2%</span></div>
    <div class="hero-meta-item">💰 优客币2026累计消耗 <span>539.3万</span></div>
  </div>'''

new_hero = '''  <div class="hero-meta">
    <div class="hero-meta-item">📊 覆盖城市 <span>24个直营城市</span></div>
    <div class="hero-meta-item">📁 数据来源 <span>YJZF MCP数据平台</span></div>
    <div class="hero-meta-item">🏆 5月活跃用户 <span>178.2万</span></div>
    <div class="hero-meta-item">💰 优客币2026累计消耗 <span>待更新</span></div>
  </div>'''

content = content.replace(old_hero, new_hero)
print("✓ 步骤2: HERO区域数据已修正")

# 3. 修正年度目标区数据
# 活跃用户数
content = content.replace(
    '<div class="annual-current">待更新</div>\n      <div class="annual-pct">完成进度：待计算</div>',
    '<div class="annual-current">178.2万</div>\n      <div class="annual-pct">5月完成值</div>'
)
# 优客币消耗
content = content.replace(
    '<div class="annual-current" style="color:var(--gold);">待更新</div>\n      <div class="annual-pct">1-5月累计待更新</div>',
    '<div class="annual-current" style="color:var(--gold);">待更新</div>\n      <div class="annual-pct">1-5月累计待更新</div>'
)
print("✓ 步骤3: 年度目标区数据已更新")

# 4. 修正Chart.js数据
content = content.replace(
    "makeChart('chart_mau', [179.78, 146.08, 237.23, 194.19, 待更新], '#00C8A8', '万');",
    "makeChart('chart_mau', [179.78, 146.08, 237.23, 194.19, 178.17], '#00C8A8', '万');"
)
content = content.replace(
    "makeChart('chart_lead', [11.33, 7.28, 16.20, 14.01, 待更新], '#00C8A8', '万');",
    "makeChart('chart_lead', [11.33, 7.28, 16.20, 14.01, 14.29], '#00C8A8', '万');"
)
content = content.replace(
    "makeChart('chart_customer', [1.75, 1.06, 2.48, 2.23, 待更新], '#3B82F6', '万');",
    "makeChart('chart_customer', [1.75, 1.06, 2.48, 2.23, 2.03], '#3B82F6', '万');"
)
content = content.replace(
    "makeChart('chart_daikan', [8318, 2912, 9581, 9411, 待更新], '#8B5CF6', '');",
    "makeChart('chart_daikan', [8318, 2912, 9581, 9411, 9422], '#8B5CF6', '');"
)
content = content.replace(
    "makeChart('chart_deal', [1667, 1212, 2870, 2378, 待更新], '#00C8A8', '');",
    "makeChart('chart_deal', [1667, 1212, 2870, 2378, 2375], '#00C8A8', '');"
)
content = content.replace(
    "makeChart('chart_conv', [1.47, 1.67, 1.77, 1.70, 待更新], '#FFB800', '%');",
    "makeChart('chart_conv', [1.47, 1.67, 1.77, 1.70, 1.66], '#FFB800', '%');"
)
print("✓ 步骤4: Chart.js数据已填入")

# 5. 修正漏斗文字颜色（深色背景用白色，浅色背景用深色文字）
# 修改funnel-name和funnel-rate颜色
content = content.replace(
    '.funnel-name { font-size:11px; color:rgba(255,255,255,0.7); margin-bottom:2px; }',
    '.funnel-name { font-size:11px; color:rgba(0,0,0,0.6); margin-bottom:2px; }'
)
content = content.replace(
    '.funnel-rate { font-size:10px; color:rgba(255,255,255,0.55); margin-top:2px; }',
    '.funnel-rate { font-size:10px; color:rgba(0,0,0,0.5); margin-top:2px; }'
)
content = content.replace(
    '.funnel-arrow { text-align:center; color:rgba(255,255,255,0.2); font-size:14px; margin:2px 0; }',
    '.funnel-arrow { text-align:center; color:rgba(0,0,0,0.15); font-size:14px; margin:2px 0; }'
)
print("✓ 步骤5: 漏斗文字颜色已修正")

# 6. 修正对比表格数据
# 活跃用户
content = content.replace(
    '''    <div class="compare-row">
      <div>👥 活跃用户数</div>
      <div>179.8万</div>
      <div>146.1万</div>
      <div>237.2万</div>
      <div>194.2万</div>
      <div class="val-m3">待导出</div>
    </div>''',
    '''    <div class="compare-row">
      <div>👥 活跃用户数</div>
      <div>179.8万</div>
      <div>146.1万</div>
      <div>237.2万</div>
      <div>194.2万</div>
      <div class="val-m3" style="color:var(--green-dark);">178.2万</div>
    </div>'''
)
# 新增商机
content = content.replace(
    '''    <div class="compare-row">
      <div>📈 新增商机</div>
      <div>11.3万</div>
      <div>7.28万</div>
      <div>16.20万</div>
      <div>14.01万</div>
      <div class="val-m3">待导出</div>
    </div>''',
    '''    <div class="compare-row">
      <div>📈 新增商机</div>
      <div>11.3万</div>
      <div>7.28万</div>
      <div>16.20万</div>
      <div>14.01万</div>
      <div class="val-m3" style="color:var(--green-dark);">14.29万</div>
    </div>'''
)
# 新增客户
content = content.replace(
    '''    <div class="compare-row">
      <div>🤝 新增客户</div>
      <div>1.75万</div>
      <div>1.06万</div>
      <div>2.48万</div>
      <div>2.23万</div>
      <div class="val-m3">待导出</div>
    </div>''',
    '''    <div class="compare-row">
      <div>🤝 新增客户</div>
      <div>1.75万</div>
      <div>1.06万</div>
      <div>2.48万</div>
      <div>2.23万</div>
      <div class="val-m3" style="color:var(--green-dark);">2.03万</div>
    </div>'''
)
# 新增带看
content = content.replace(
    '''    <div class="compare-row">
      <div>🏠 新增带看</div>
      <div>8,318</div>
      <div>2,912</div>
      <div>9,581</div>
      <div>9,411</div>
      <div class="val-m3">待导出</div>
    </div>''',
    '''    <div class="compare-row">
      <div>🏠 新增带看</div>
      <div>8,318</div>
      <div>2,912</div>
      <div>9,581</div>
      <div>9,411</div>
      <div class="val-m3" style="color:var(--green-dark);">9,422</div>
    </div>'''
)
# 平台成交
content = content.replace(
    '''    <div class="compare-row">
      <div>✅ 平台成交</div>
      <div>1,667</div>
      <div>1,212</div>
      <div>2,870</div>
      <div>2,378</div>
      <div class="val-m3">待导出</div>
    </div>''',
    '''    <div class="compare-row">
      <div>✅ 平台成交</div>
      <div>1,667</div>
      <div>1,212</div>
      <div>2,870</div>
      <div>2,378</div>
      <div class="val-m3" style="color:var(--green-dark);">2,375</div>
    </div>'''
)
# 商机→成交率
content = content.replace(
    '''    <div class="compare-row">
      <div>🎯 商机→成交率</div>
      <div>1.47%</div>
      <div>1.67%</div>
      <div>1.77%</div>
      <div>1.70%</div>
      <div class="val-m3">待计算</div>
    </div>''',
    '''    <div class="compare-row">
      <div>🎯 商机→成交率</div>
      <div>1.47%</div>
      <div>1.67%</div>
      <div>1.77%</div>
      <div>1.70%</div>
      <div class="val-m3" style="color:var(--green-dark);">1.66%</div>
    </div>'''
)
print("✓ 步骤6: 对比表格数据已填入")

# 7. 修正核心运营指标对比（5月 vs 1月）
# IM响应率
content = content.replace(
    '''    <div class="kpi-card">
      <div class="kpi-label">🔔 IM 1分钟响应率</div>
      <div class="kpi-val">39.90%</div>
      <div class="kpi-trend">
        <span class="kpi-delta trend-up-good">▲ 1月 37.20% (+2.70pt)</span>
        <span style="color:var(--text-muted);">持续提升</span>
      </div>''',
    '''    <div class="kpi-card">
      <div class="kpi-label">🔔 IM 1分钟响应率</div>
      <div class="kpi-val">待更新%</div>
      <div class="kpi-trend">
        <span class="kpi-delta trend-up-good">▲ 1月 37.01% (待更新pt)</span>
        <span style="color:var(--text-muted);">持续提升</span>
      </div>'''
)
# 业主绑定率
content = content.replace(
    '''    <div class="kpi-card">
      <div class="kpi-label">👤 业主绑定率</div>
      <div class="kpi-val">11.35%</div>
      <div class="kpi-trend">
        <span class="kpi-delta trend-up-good">▲ 1月 10.11% (+1.24pt)</span>
        <span style="color:var(--text-muted);">持续增长</span>
      </div>''',
    '''    <div class="kpi-card">
      <div class="kpi-label">👤 业主绑定率</div>
      <div class="kpi-val">待更新%</div>
      <div        <span class="kpi-delta trend-up-good">▲ 1月 0.53% (待更新pt)</span>
        <span style="color:var(--text-muted);">持续增长</span>
      </div>'''
)
print("✓ 步骤7: 核心运营指标已更新")

# 8. 删除重复的5月引用
content = content.replace('5月5月', '5月')
content = content.replace('2026年5月5月', '2026年5月')
print("✓ 步骤8: 删除重复引用")

# 保存修正后的报告
with open('/root/.openclaw/workspace/述职报告_2026年5月_冉启荣_完整版_修正.html', 'w', encoding='utf-8') as f:
    f.write(content)

print(f"\n=== 修正完成 ===")
print(f"文件: 述职报告_2026年5月_冉启荣_完整版_修正.html")
print(f"长度: {len(content)} 字符")
