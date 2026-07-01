# 读取报告
with open('/root/.openclaw/workspace/述职报告_2026年5月_冉启荣_完整版_最终修正.html', 'r', encoding='utf-8') as f:
    content = f.read()

print("=== 修正优客币总额和虚拟号数据 ===")

# 1. 修正优客币累计：1591.12万 → 1629.46万
content = content.replace('1591.12万', '1629.46万')
content = content.replace('1591.12万', '1629.46万')
print("✓ 优客币累计已修正：1591.12万 → 1629.46万")

# 2. 修正优客币年度进度：31.82% → 32.59%
content = content.replace('年度进度 31.82%', '年度进度 32.59%')
content = content.replace('width:31.82%', 'width:32.59%')
print("✓ 优客币年度进度已修正：31.82% → 32.59%")

# 3. 修正核心运营指标对比 - 虚拟号接听率
old_phone = '''    <div class="kpi-card">
      <div class="kpi-label">📞 虚拟号接听率</div>
      <div class="kpi-val">69.92%</div>
      <div class="kpi-trend">
        <span class="kpi-delta trend-down-bad">▼ 1月 74.64% (-4.72pt)</span>
        <span style="color:var(--text-muted);">需关注</span>
      </div>
      <div style="margin-top:10px; padding:8px; background:rgba(255,75,75,0.06); border-radius:6px; font-size:11px; color:#FF9090;">
        ⚠️ 5月接听率有所下降，需关注
      </div>
    </div>'''

new_phone = '''    <div class="kpi-card">
      <div class="kpi-label">📞 虚拟号接听率</div>
      <div class="kpi-val">76.05%</div>
      <div class="kpi-trend">
        <span class="kpi-delta trend-up-good">▲ 1月 74.64% (+1.41pt)</span>
        <span style="color:var(--text-muted);">持续提升</span>
      </div>
      <div style="margin-top:10px; padding:8px; background:rgba(0,155,135,0.06); border-radius:6px; font-size:11px; color:var(--green-light);">
        ✅ 5月接听率持续提升，表现良好
      </div>
    </div>'''

content = content.replace(old_phone, new_phone)
print("✓ 核心运营指标-虚拟号接听率已修正：69.92% → 76.05%")

# 4. 修正优客币消耗分析中的累计
content = content.replace(
    '<div style="font-size:32px; font-weight:900; color:var(--gold);">1591.12万</div>',
    '<div style="font-size:32px; font-weight:900; color:var(--gold);">1629.46万</div>'
)
content = content.replace(
    '<div style="font-size:13px; color:var(--text-muted); margin-top:4px;">完成 31.82%</div>',
    '<div style="font-size:13px; color:var(--text-muted); margin-top:4px;">完成 32.59%</div>'
)
content = content.replace(
    '<div style="width:31.82%; height:100%; background:linear-gradient(90deg,var(--gold),var(--gold-light)); border-radius:5px;"></div>',
    '<div style="width:32.59%; height:100%; background:linear-gradient(90deg,var(--gold),var(--gold-light)); border-radius:5px;"></div>'
)
print("✓ 优客币消耗分析-累计已修正")

# 5. 修正5月重点工作中的累计
content = content.replace(
    '1-5月累计1591.12万',
    '1-5月累计1629.46万'
)
print("✓ 5月重点工作-优客币累计已修正")

# 保存
with open('/root/.openclaw/workspace/述职报告_2026年5月_冉启荣_完整版_数据修正最终版.html', 'w', encoding='utf-8') as f:
    f.write(content)

print(f"\n=== 修正完成 ===")
print(f"文件: 述职报告_2026年5月_冉启荣_完整版_数据修正最终版.html")
