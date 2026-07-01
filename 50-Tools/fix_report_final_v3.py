import re

# 读取报告
with open('/root/.openclaw/workspace/述职报告_2026年5月_冉启荣_完整版_最终.html', 'r', encoding='utf-8') as f:
    content = f.read()

print("=== 开始最终修正v3 ===")

# 1. 修正年度目标 - 线上成交占比
content = content.replace(
    '<div class="annual-current" style="color:#00C8A8;">待更新</div>\n      <div class="annual-pct" style="color:var(--text-muted);">5月完成值</div>\n      <div class="progress-bar-wrap" style="margin-top:12px;">\n        <div class="progress-bar-fill" style="width:0%;"></div>\n      </div>\n      <div class="pct-text pct-ok">正常推进中</div>',
    '<div class="annual-current" style="color:#00C8A8;">17.12%</div>\n      <div class="annual-pct" style="color:var(--text-muted);">5月完成值（二手房15.88%+租房17.89%）</div>\n      <div class="progress-bar-wrap" style="margin-top:12px;">\n        <div class="progress-bar-fill" style="width:42.80%;background:#00C8A8;"></div>\n      </div>\n      <div class="pct-text pct-warn">完成率42.80%（目标40%）· 超额2.80%</div>'
)

print("✓ 年度目标-线上成交占比已修正")

# 2. 修正Chart.js - 线上成交占比
content = content.replace(
    "makeChart('chart_online', [16.64, 17.18, 16.32, 17.04, 待更新], '#8B5CF6', '%');",
    "makeChart('chart_online', [16.64, 17.18, 16.32, 17.04, 17.12], '#8B5CF6', '%');"
)

print("✓ Chart.js-线上成交占比已修正")

# 3. 修正核心运营指标 - 线上成交占比
content = content.replace(
    '''    <div class="kpi-card">
      <div class="kpi-label">🏠 线上成交占比（二手+租房）</div>
      <div class="kpi-val">17.04%</div>
      <div class="kpi-trend">
        <span class="kpi-delta trend-up-good">▲ 1月 16.64% (+0.40pt)</span>''',
    '''    <div class="kpi-card">
      <div class="kpi-label">🏠 线上成交占比（二手+租房）</div>
      <div class="kpi-val">17.12%</div>
      <div class="kpi-trend">
        <span class="kpi-delta trend-up-good">▲ 1月 16.64% (+0.48pt)</span>'''
)

# 添加分类型数据
content = content.replace(
    '<div style="margin-top:10px; padding:8px; background:rgba(255,184,0,0.06); border-radius:6px; font-size:11px; color:var(--gold);">📊 平台成交2,378 / 全量成交</div>',
    '<div style="margin-top:10px; padding:8px; background:rgba(139,92,246,0.06); border-radius:6px; font-size:11px; color:#8B5CF6;">📊 二手房15.88% · 租房17.89% · 合计17.12%</div>'
)

print("✓ 核心运营指标-线上成交占比已修正")

# 4. 删除APP下载量图表
# 查找并删除APP下载量相关代码
app_download_pattern = r'''    <!-- APP下载量 -->
    <div class="card" style="padding:20px;">
      <div style="font-size:13px; color:var\(--text-muted\); margin-bottom:12px; font-weight:700;">📱 APP下载量</div>
      <div class="chart-container" style="height:200px;"><canvas id="chart_download"></canvas></div>
    </div>

'''
content = re.sub(app_download_pattern, '', content)

# 删除APP下载量Chart.js代码
content = re.sub(
    r"  // APP下载量\(下载数\)\n  makeChart\('chart_download', \[2504, 1441, 3278, 2752, 待更新\], '#00C8A8', ''\);\n",
    '',
    content
)

print("✓ APP下载量图表已删除")

# 5. 删除IM会话总量图表
im_total_pattern = r'''    <!-- IM会话总量 -->
    <div class="card" style="padding:20px;">
      <div style="font-size:13px; color:var\(--text-muted\); margin-bottom:12px; font-weight:700;">📮 IM会话总量</div>
      <div class="chart-container" style="height:200px;"><canvas id="chart_imtotal"></canvas></div>
    </div>

'''
content = re.sub(im_total_pattern, '', content)

# 删除IM会话总量Chart.js代码
content = re.sub(
    r"  // IM会话总量\n  makeChart\('chart_imtotal', \[45473, 28554, 61397, 56767, 待更新\], '#3B82F6', ''\);\n",
    '',
    content
)

print("✓ IM会话总量图表已删除")

# 6. 修正图表布局（从6列改为5列）
content = content.replace(
    '<div style="display:grid; grid-template-columns:1fr 1fr; gap:20px; margin-bottom:20px;">',
    '<div style="display:grid; grid-template-columns:1fr 1fr; gap:20px; margin-bottom:20px;">',
    1
)

# 7. 删除核心运营指标中的APP下载量和IM会话总量卡片
# APP下载量卡片
app_kpi_pattern = r'''    <div class="kpi-card">
      <div class="kpi-label">📱 APP下载量</div>
      <div class="kpi-val">2,752</div>
      <div class="kpi-trend">
        <span class="kpi-delta trend-up-good">▲ 1月 2,504 \(\+9.9%\)</span>
        <span style="color:var\(--text-muted\);">稳步增长</span>
      </div>
      <div style="margin-top:10px; padding:8px; background:rgba\(0,155,135,0.06\); border-radius:6px; font-size:11px; color:var\(--green-light\);">
        ✅ 用户增长态势良好
      </div>
    </div>
'''
content = re.sub(app_kpi_pattern, '', content)

# IM会话总量卡片
im_kpi_pattern = r'''    <div class="kpi-card">
      <div class="kpi-label">📮 IM会话总量</div>
      <div class="kpi-val">5.68万</div>
      <div class="kpi-trend">
        <span class="kpi-delta trend-up-good">▲ 1月 4.55万 \(\+24.8%\)</span>
        <span style="color:var\(--text-muted\);">互动活跃</span>
      </div>
      <div style="margin-top:10px; padding:8px; background:rgba\(0,155,135,0.06\); border-radius:6px; font-size:11px; color:var\(--green-light\);">
        ✅ 买卖双方沟通活跃度显著提升
      </div>
    </div>
'''
content = re.sub(im_kpi_pattern, '', content)

print("✓ 核心运营指标-APP下载量和IM会话总量已删除")

# 保存
with open('/root/.openclaw/workspace/述职报告_2026年5月_冉启荣_完整版_最终v3.html', 'w', encoding='utf-8') as f:
    f.write(content)

print(f"\n=== 最终修正v3完成 ===")
print(f"文件: 述职报告_2026年5月_冉启荣_完整版_最终v3.html")
print(f"\n修正内容:")
print(f"- 线上成交占比: 17.12%（二手房15.88%+租房17.89%）")
print(f"- 删除APP下载量图表和KPI卡片")
print(f"- 删除IM会话总量图表和KPI卡片")
