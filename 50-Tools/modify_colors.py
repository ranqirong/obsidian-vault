import re

# 读取v1报告
with open('/root/.openclaw/workspace/述职报告_2026年5月_冉启荣_完整版_v1.html', 'r', encoding='utf-8') as f:
    content = f.read()

print("=== 开始修改颜色主题 ===")

# 修改CSS变量（深色→浅色）
old_vars = """:root {
    --green: #009B87;
    --green-light: #00C8A8;
    --green-dark: #007A6B;
    --gold: #FFB800;
    --gold-light: #FFCC44;
    --red: #FF4B4B;
    --blue: #3B82F6;
    --bg: #0F1923;
    --card: #162130;
    --card2: #1C2D3F;
    --border: rgba(0,155,135,0.25);
    --text: #E8F4F2;
    --text-muted: #7A9E9A;
  }"""

new_vars = """:root {
    --green: #009B87;
    --green-light: #00C8A8;
    --green-dark: #007A6B;
    --gold: #FFB800;
    --gold-light: #FFCC44;
    --red: #FF4B4B;
    --blue: #3B82F6;
    --bg: #F8FAFB;
    --card: #FFFFFF;
    --card2: #F5F7F9;
    --border: rgba(0,155,135,0.15);
    --text: #1A1A2E;
    --text-muted: #5A6C7D;
  }"""

content = content.replace(old_vars, new_vars)

print("✓ CSS变量修改完成")

# 修改body背景
content = content.replace(
    'body { background:var(--bg); color:var(--text);',
    'body { background:var(--bg); color:var(--text);'
)

# 修改hero背景（深色渐变→浅色渐变）
content = content.replace(
    'background:linear-gradient(135deg,#0A1520 0%,#112233 50%,#0A1B15 100%);',
    'background:linear-gradient(135deg,#FFFFFF 0%,#F0F7F5 50%,#E8F4F2 100%);'
)

# 修改hero标题颜色
content = content.replace(
    'background:linear-gradient(90deg,#fff,var(--green-light));',
    'background:linear-gradient(90deg,var(--text),var(--green-dark));'
)

# 修改section-title颜色
content = content.replace(
    '.section-title { font-size:18px; font-weight:800; color:#fff;',
    '.section-title { font-size:18px; font-weight:800; color:var(--text);'
)

# 修改annual-section背景
content = content.replace(
    'background:linear-gradient(135deg,rgba(0,155,135,0.08) 0%,rgba(0,155,135,0.03) 100%);',
    'background:linear-gradient(135deg,rgba(0,155,135,0.05) 0%,rgba(0,155,135,0.02) 100%);'
)

# 修改card背景
content = content.replace(
    'background:var(--card); border:1px solid var(--border);',
    'background:var(--card); border:1px solid var(--border); box-shadow:0 2px 8px rgba(0,0,0,0.04);'
)

# 修改compare-header背景
content = content.replace(
    'background:var(--card2); border-radius:12px 12px 0 0; border:1px solid var(--border);',
    'background:var(--card2); border-radius:12px 12px 0 0; border:1px solid var(--border);'
)

# 修改compare-body背景
content = content.replace(
    'border:1px solid var(--border); border-radius:0 0 12px 12px; overflow:hidden;',
    'border:1px solid var(--border); border-radius:0 0 12px 12px; overflow:hidden; background:var(--card);'
)

# 修改compare-row文字颜色
content = content.replace(
    '.compare-row > div { padding:12px 16px; text-align:center; font-size:14px; }',
    '.compare-row > div { padding:12px 16px; text-align:center; font-size:14px; color:var(--text); }'
)

# 修改work-text strong颜色
content = content.replace(
    '.work-text strong { color:#fff; font-weight:600; }',
    '.work-text strong { color:var(--text); font-weight:600; }'
)

# 修改kpi-val颜色
content = content.replace(
    '.kpi-val { font-size:24px; font-weight:900; color:#fff;',
    '.kpi-val { font-size:24px; font-weight:900; color:var(--text);'
)

# 修改funnel-card-title颜色
content = content.replace(
    '.funnel-card-title { text-align:center; font-size:13px; margin-bottom:16px; font-weight:700; }',
    '.funnel-card-title { text-align:center; font-size:13px; margin-bottom:16px; font-weight:700; color:var(--text); }'
)

# 修改funnel-value颜色
content = content.replace(
    '.funnel-value { font-size:16px; font-weight:900; color:#fff; }',
    '.funnel-value { font-size:16px; font-weight:900; color:var(--text); }'
)

# 修改work-card-title颜色
content = content.replace(
    '.work-card-title { font-size:14px; font-weight:800; color:#fff;',
    '.work-card-title { font-size:14px; font-weight:800; color:var(--text);'
)

# 修改april-title/may-title颜色（需要统一为may）
content = content.replace(
    '.april-title { font-size:14px; font-weight:800; color:#fff;',
    '.april-title { font-size:14px; font-weight:800; color:var(--text);'
)

# 修改forecast-card边框
content = content.replace(
    'border:1px solid rgba(139,92,246,0.3);',
    'border:1px solid rgba(139,92,246,0.2);'
)

# 修改footer-alert背景
content = content.replace(
    'background:rgba(139,92,246,0.1);',
    'background:rgba(139,92,246,0.05);'
)

print("✓ 颜色主题修改完成")

# 保存v2
with open('/root/.openclaw/workspace/述职报告_2026年5月_冉启荣_完整版_v2.html', 'w', encoding='utf-8') as f:
    f.write(content)

print(f"\n=== 颜色修改完成 ===")
print(f"新报告已保存: 述职报告_2026年5月_冉启荣_完整版_v2.html")
