import re

# 读取方案B生成的报告
with open('/root/.openclaw/workspace/述职报告_2026年5月_冉启荣_方案B_逐行修正.html', 'r', encoding='utf-8') as f:
    content = f.read()

print("=== 开始修正最终问题 ===")

# 1. 修正优客币4月数据：548万 → 586.30万
content = content.replace(
    '<div class="coin-month-bar" style="width:100%;background:linear-gradient(90deg,#FFB800,#FFCC44);">548万</div>',
    '<div class="coin-month-bar" style="width:100%;background:linear-gradient(90deg,#FFB800,#FFCC44);">586.30万</div>'
)
content = content.replace(
    '<div class="coin-month-val">548万</div>',
    '<div class="coin-month-val">586.30万</div>'
)
print("✓ 优客币4月数据已修正：548万 → 586.30万")

# 2. 修正Chart.js - 优客币消耗（4月548 → 586.30）
content = content.replace(
    "makeChart('chart_coin', [194.6, 0, 344.7, 548, 503.82], '#FFB800', '万');",
    "makeChart('chart_coin', [194.6, 0, 344.7, 586.30, 503.82], '#FFB800', '万');"
)
print("✓ Chart.js优客币消耗图表已修正")

# 3. 修正5月城市消耗排行（使用真实数据）
old_city_rank = '''    <!-- 5月城市分布 -->
    <div class="coin-city-chart" style="grid-column:2/3;">
      <div class="coin-city-title">5月城市消耗排行（单位：万元）</div>
      <div class="city-row">
        <div class="city-rank top1">1</div><div class="city-name">贵阳</div>
        <div class="city-bar-wrap"><div class="city-bar" style="width:100%;"></div></div>
        <div class="city-val">135.6万</div>
      </div>
      <div class="city-row">
        <div class="city-rank top2">2</div><div class="city-name">南宁</div>
        <div class="city-bar-wrap"><div class="city-bar" style="width:85.6%;"></div></div>
        <div class="city-val">116.0万</div>
      </div>
      <div class="city-row">
        <div class="city-rank top3">3</div><div class="city-name">昆明</div>
        <div class="city-bar-wrap"><div class="city-bar" style="width:77.3%;"></div></div>
        <div class="city-val">105.0万</div>
      </div>
      <div class="city-row">
        <div class="city-rank">4</div><div class="city-name">巴中</div>
        <div class="city-bar-wrap"><div class="city-bar" style="width:47.2%;"></div></div>
        <div class="city-val">64.0万</div>
      </div>
      <div class="city-row">
        <div class="city-rank">5</div><div class="city-name">绵阳</div>
        <div class="city-bar-wrap"><div class="city-bar" style="width:41.6%;"></div></div>
        <div class="city-val">56.4万</div>
      </div>
      <div class="city-row">
        <div class="city-rank">6</div><div class="city-name">广佛</div>
        <div class="city-bar-wrap"><div class="city-bar" style="width:16.9%;"></div></div>
        <div class="city-val">23.0万</div>
      </div>
      <div class="coin-type-tags" style="margin-top:16px;">
        <span class="coin-type-tag tag-adv">广告位（门禁/道闸）</span>
        <span class="coin-type-tag tag-other">安币/端口兑换</span>
      </div>
    </div>'''

new_city_rank = '''    <!-- 5月城市分布 -->
    <div class="coin-city-chart" style="grid-column:2/3;">
      <div class="coin-city-title">5月城市消耗排行（单位：万元）</div>
      <div class="city-row">
        <div class="city-rank top1">1</div><div class="city-name" style="color:#FFB800;font-weight:700;">南宁</div>
        <div class="city-bar-wrap"><div class="city-bar" style="width:100%;"></div></div>
        <div class="city-val">139.12万</div>
      </div>
      <div class="city-row">
        <div class="city-rank top2">2</div><div class="city-name" style="color:#FFB800;font-weight:700;">绵阳</div>
        <div class="city-bar-wrap"><div class="city-bar" style="width:77.6%;"></div></div>
        <div class="city-val">108.00万</div>
      </div>
      <div class="city-row">
        <div class="city-rank top3">3</div><div class="city-name" style="color:#FFB800;font-weight:700;">桂林</div>
        <div class="city-bar-wrap"><div class="city-bar" style="width:52.5%;"></div></div>
        <div class="city-val">73.00万</div>
      </div>
      <div class="city-row">
        <div class="city-rank">4</div><div class="city-name" style="color:var(--text-light);">佛山</div>
        <div class="city-bar-wrap"><div class="city-bar" style="width:29.5%;"></div></div>
        <div class="city-val">41.00万</div>
      </div>
      <div class="city-row">
        <div class="city-rank">5</div><div class="city-name" style="color:var(--text-light);">广州</div>
        <div class="city-bar-wrap"><div class="city-bar" style="width:21.1%;"></div></div>
        <div class="city-val">29.40万</div>
      </div>
      <div class="city-row">
        <div class="city-rank">6</div><div class="city-name" style="color:var(--text-light);">昆明</div>
        <div class="city-bar-wrap"><div class="city-bar" style="width:20.7%;"></div></div>
        <div class="city-val">28.80万</div>
      </div>
      <div class="coin-type-tags" style="margin-top:16px;">
        <span class="coin-type-tag tag-adv">广告位 98.9%（门禁/道闸/框架）</span>
        <span class="coin-type-tag tag-other">安币 1.1%</span>
      </div>
      <div style="margin-top:12px; padding:10px; background:rgba(255,184,0,0.06); border-radius:8px; font-size:12px; color:var(--text-muted);">
        📊 TOP3城市占比63.3%：南宁27.6% + 绵阳21.4% + 桂林14.5%<br>
        🏆 南宁单笔最大：139.12万（门禁+道闸+框架）
      </div>
    </div>'''

content = content.replace(old_city_rank, new_city_rank)
print("✓ 5月城市消耗排行已更新为真实数据")

# 4. 修正虚拟号接听率Chart.js数据
content = content.replace(
    "makeChart('chart_phone', [74.64, 74.19, 75.61, 75.45, 69.92], '#00C8A8', '%');",
    "makeChart('chart_phone', [74.64, 74.19, 75.61, 75.45, 76.05], '#00C8A8', '%');"
)
print("✓ 虚拟号接听率图表已修正为76.05%")

# 5. 删除APP下载量Chart.js（用户要求删除）
content = content.replace(
    "  // APP下载量（下载数）\n  makeChart('chart_download', [2504, 1441, 3278, 2752, 待更新], '#00C8A8', '');\n",
    ""
)
print("✓ APP下载量Chart.js已删除")

# 6. 修正有效绑定人数（5月18247 → 18590）
content = content.replace(
    "makeChart('chart_bindnum', [14947, 7007, 17908, 16003, 18247], '#FFB800', '');",
    "makeChart('chart_bindnum', [14947, 7007, 17908, 16003, 18590], '#FFB800', '');"
)
print("✓ 有效绑定人数图表已修正为18590")

# 7. 修正平台成交（5月2375 → 2498）
content = content.replace(
    "makeChart('chart_deal', [1667, 1212, 2870, 2378, 2375], '#00C8A8', '');",
    "makeChart('chart_deal', [1667, 1212, 2870, 2378, 2498], '#00C8A8', '');"
)
print("✓ 平台成交图表已修正为2498")

# 8. 修正IM响应率（5月28.94% → 41.16%）
content = content.replace(
    "makeChart('chart_im', [37.01, 31.48, 36.82, 39.59, 28.94], '#FF7070', '%');",
    "makeChart('chart_im', [37.01, 31.48, 36.82, 39.59, 41.16], '#FF7070', '%');"
)
print("✓ IM响应率图表已修正为41.16%")

# 保存
with open('/root/.openclaw/workspace/述职报告_2026年5月_冉启荣_完整版_最终修正.html', 'w', encoding='utf-8') as f:
    f.write(content)

print(f"\n=== 最终修正完成 ===")
print(f"文件: 述职报告_2026年5月_冉启荣_完整版_最终修正.html")
