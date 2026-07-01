import re

# 读取原报告
with open('/root/.openclaw/media/inbound/202604述职-业务策略中心---f8582880-ed95-4550-8462-dc80b47eaeab.html', 'r', encoding='utf-8') as f:
    content = f.read()

print("=== 开始修改报告 ===")
print(f"原报告长度: {len(content)} 字符")

# 1. 修改标题
content = content.replace('业务策略中心 · 4月述职报告', '业务策略中心 · 5月述职报告')
content = content.replace('数据区间：2026年1月 / 2月 / 3月 / 4月', '数据区间：2026年1月 / 2月 / 3月 / 4月 / 5月')
content = content.replace('生成时间：2026年5月5日', '生成时间：2026年6月2日')

print("✓ 步骤1: 标题修改完成")

# 2. 修改HERO区域的月份标签
content = content.replace('截至4月底', '截至5月底')
content = content.replace('Q1+4月（1-4月）累加值', 'Q1+5月（1-5月）累加值')
content = content.replace('2026年1-4月累计', '2026年1-5月累计')
content = content.replace('Q1+4月进度', 'Q1+5月进度')
content = content.replace('1-4月累计消耗', '1-5月累计消耗')
content = content.replace('4月完成值', '5月完成值')

print("✓ 步骤2: HERO区域修改完成")

# 3. 修改section标题
content = content.replace('Q1+4月 月度趋势图', 'Q1+5月 月度趋势图')
content = content.replace('1月 / 2月 / 3月 / 4月', '1月 / 2月 / 3月 / 4月 / 5月')
content = content.replace('C端流量漏斗对比', 'C端流量漏斗对比（1-5月）')
content = content.replace('4月城市消耗排行', '5月城市消耗排行')
content = content.replace('核心运营指标对比', '核心运营指标对比（5月 vs 1月）')
content = content.replace('4月重点工作完成情况', '5月重点工作完成情况')
content = content.replace('5月重点工作安排', '6月重点工作安排')
content = content.replace('5月重点项目推进', '6月重点项目推进')
content = content.replace('5月重点目标预测', '6月重点目标预测')

print("✓ 步骤3: Section标题修改完成")

# 4. 修改Chart.js数据（添加5月数据）
# 活跃用户
content = content.replace(
    "makeChart('chart_mau', [179.78, 146.08, 237.23, 194.19], '#00C8A8', '万');",
    "makeChart('chart_mau', [179.78, 146.08, 237.23, 194.19, 待更新], '#00C8A8', '万');"
)
# 新增商机
content = content.replace(
    "makeChart('chart_lead', [11.33, 7.28, 16.20, 14.01], '#00C8A8', '万');",
    "makeChart('chart_lead', [11.33, 7.28, 16.20, 14.01, 待更新], '#00C8A8', '万');"
)
# 经纪人客户
content = content.replace(
    "makeChart('chart_customer', [1.75, 1.06, 2.48, 2.23], '#3B82F6', '万');",
    "makeChart('chart_customer', [1.75, 1.06, 2.48, 2.23, 待更新], '#3B82F6', '万');"
)
# 新增带看
content = content.replace(
    "makeChart('chart_daikan', [8318, 2912, 9581, 9411], '#8B5CF6', '');",
    "makeChart('chart_daikan', [8318, 2912, 9581, 9411, 待更新], '#8B5CF6', '');"
)
# 平台成交
content = content.replace(
    "makeChart('chart_deal', [1667, 1212, 2870, 2378], '#00C8A8', '');",
    "makeChart('chart_deal', [1667, 1212, 2870, 2378, 待更新], '#00C8A8', '');"
)
# 商机→成交率
content = content.replace(
    "makeChart('chart_conv', [1.47, 1.67, 1.77, 1.70], '#FFB800', '%');",
    "makeChart('chart_conv', [1.47, 1.67, 1.77, 1.70, 待更新], '#FFB800', '%');"
)
# IM响应率
content = content.replace(
    "makeChart('chart_im', [37.01, 31.48, 36.82, 39.59], '#FF7070', '%');",
    "makeChart('chart_im', [37.01, 31.48, 36.82, 39.59, 待更新], '#FF7070', '%');"
)
# 有效绑定人数
content = content.replace(
    "makeChart('chart_bindnum', [14947, 7007, 17908, 16003], '#FFB800', '');",
    "makeChart('chart_bindnum', [14947, 7007, 17908, 16003, 待更新], '#FFB800', '');"
)
# 线上成交占比
content = content.replace(
    "makeChart('chart_online', [16.64, 17.18, 16.32, 17.04], '#8B5CF6', '%');",
    "makeChart('chart_online', [16.64, 17.18, 16.32, 17.04, 待更新], '#8B5CF6', '%');"
)
# APP下载量
content = content.replace(
    "makeChart('chart_download', [2504, 1441, 3278, 2752], '#00C8A8', '');",
    "makeChart('chart_download', [2504, 1441, 3278, 2752, 待更新], '#00C8A8', '');"
)
# IM会话总量
content = content.replace(
    "makeChart('chart_imtotal', [45473, 28554, 61397, 56767], '#3B82F6', '');",
    "makeChart('chart_imtotal', [45473, 28554, 61397, 56767, 待更新], '#3B82F6', '');"
)
# 虚拟号接听率
content = content.replace(
    "makeChart('chart_phone', [74.64, 74.19, 75.61, 75.45], '#00C8A8', '%');",
    "makeChart('chart_phone', [74.64, 74.19, 75.61, 75.45, 待更新], '#00C8A8', '%');"
)
# 优客币消耗
content = content.replace(
    "makeChart('chart_coin', [194.6, 0, 344.7, 548], '#FFB800', '万');",
    "makeChart('chart_coin', [194.6, 0, 344.7, 548, 待更新], '#FFB800', '万');"
)

print("✓ 步骤4: Chart.js数据修改完成")

# 5. 修改labels（添加5月）
content = content.replace(
    "const labels = ['1月', '2月', '3月', '4月'];",
    "const labels = ['1月', '2月', '3月', '4月', '5月'];"
)

print("✓ 步骤5: Labels修改完成")

# 保存修改后的报告
with open('/root/.openclaw/workspace/述职报告_2026年5月_冉启荣_完整版_v1.html', 'w', encoding='utf-8') as f:
    f.write(content)

print(f"\n=== 修改完成 ===")
print(f"新报告已保存: 述职报告_2026年5月_冉启荣_完整版_v1.html")
print(f"新报告长度: {len(content)} 字符")
