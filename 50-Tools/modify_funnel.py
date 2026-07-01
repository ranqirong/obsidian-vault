import re

# 读取v2报告
with open('/root/.openclaw/workspace/述职报告_2026年5月_冉启荣_完整版_v2.html', 'r', encoding='utf-8') as f:
    content = f.read()

print("=== 开始修改漏斗部分 ===")

# 修改funnel-wrap为5列
content = content.replace(
    '.funnel-wrap { display:grid; grid-template-columns:repeat(4,1fr); gap:12px; }',
    '.funnel-wrap { display:grid; grid-template-columns:repeat(5,1fr); gap:12px; }'
)

print("✓ 漏斗布局修改为5列")

# 在4月漏斗后添加5月漏斗
# 找到4月漏斗的结束位置
funnel_end = '''      </div>
    </div>

  </div>
</div><!-- /funnel-section -->'''

funnel_with_5month = '''      </div>
    </div>

    <!-- 5月漏斗 -->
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
    </div>

  </div>
</div><!-- /funnel-section -->'''

content = content.replace(funnel_end, funnel_with_5month)

print("✓ 5月漏斗添加完成")

# 修改对比表格表头（添加5月）
content = content.replace(
    '<div><span class="month-label" style="background:rgba(139,92,246,0.2);color:#A78BFA;">4月</span></div>\n    </div>\n    <div class="compare-body">',
    '<div><span class="month-label" style="background:rgba(139,92,246,0.2);color:#A78BFA;">4月</span></div>\n      <div><span class="month-label" style="background:rgba(0,155,135,0.2);color:var(--green-dark);">5月</span></div>\n    </div>\n    <div class="compare-body">'
)

# 修改对比表格grid-template-columns
content = content.replace(
    '.compare-header { display:grid; grid-template-columns:160px 1fr 1fr 1fr 1fr;',
    '.compare-header { display:grid; grid-template-columns:160px 1fr 1fr 1fr 1fr 1fr;'
)
content = content.replace(
    '.compare-row { display:grid; grid-template-columns:160px 1fr 1fr 1fr 1fr;',
    '.compare-row { display:grid; grid-template-columns:160px 1fr 1fr 1fr 1fr 1fr;'
)

print("✓ 对比表格修改为5列")

# 保存v3
with open('/root/.openclaw/workspace/述职报告_2026年5月_冉启荣_完整版_v3.html', 'w', encoding='utf-8') as f:
    f.write(content)

print(f"\n=== 漏斗修改完成 ===")
print(f"新报告已保存: 述职报告_2026年5月_冉启荣_完整版_v3.html")
