import re

# 读取v4报告
with open('/root/.openclaw/workspace/述职报告_2026年5月_冉启荣_完整版_v4.html', 'r', encoding='utf-8') as f:
    content = f.read()

print("=== 最终检查 ===")

# 检查关键修改点
checks = [
    ('标题', '业务策略中心 · 5月述职报告'),
    ('数据区间', '数据区间：2026年1月 / 2月 / 3月 / 4月 / 5月'),
    ('年度目标', '截至5月底'),
    ('月度趋势图', 'Q1+5月 月度趋势图'),
    ('漏斗对比', 'C端流量漏斗对比（1-5月）'),
    ('优客币分析', '优客币消耗分析'),
    ('核心指标', '核心运营指标对比（5月 vs 1月）'),
    ('5月工作完成', '5月重点工作完成情况'),
    ('6月工作安排', '6月重点工作安排'),
    ('6月重点项目', '6月重点项目推进'),
    ('6月目标预测', '6月重点目标预测'),
]

for check_name, check_text in checks:
    if check_text in content:
        print(f"✓ {check_name}: 已修改")
    else:
        print(f"✗ {check_name}: 未找到 '{check_text}'")

# 检查是否还有未修改的4月引用
remaining_4month = content.count('4月') - content.count('5月')
print(f"\n剩余4月引用数量: {remaining_4month}")

# 检查Chart.js labels
if "const labels = ['1月', '2月', '3月', '4月', '5月']" in content:
    print("✓ Chart.js labels已修改为5个月")
else:
    print("✗ Chart.js labels未正确修改")

# 检查浅色主题
if '--bg: #F8FAFB;' in content:
    print("✓ 浅色主题已应用")
else:
    print("✗ 浅色主题未应用")

# 保存最终版本
with open('/root/.openclaw/workspace/述职报告_2026年5月_冉启荣_完整版.html', 'w', encoding='utf-8') as f:
    f.write(content)

print(f"\n=== 最终版本已生成 ===")
print(f"文件: 述职报告_2026年5月_冉启荣_完整版.html")
print(f"长度: {len(content)} 字符")
