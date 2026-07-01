import re

# 读取v3报告
with open('/root/.openclaw/workspace/述职报告_2026年5月_冉启荣_完整版_v3.html', 'r', encoding='utf-8') as f:
    content = f.read()

print("=== 开始修改工作部分 ===")

# 1. 修改4月重点工作完成情况 → 5月重点工作完成情况
# 更新内容基于你提供的信息
old_work_4month = '''<!-- ===== 4月重点工作完成情况 ===== -->
<div class="mb-28">
  <div class="section-title">✅ 4月重点工作完成情况 <span class="badge badge-green">业务策略中心</span></div>
  <div class="work-grid">

    <div class="work-card">
      <div class="work-card-title">
        <div class="work-icon" style="background:rgba(0,155,135,0.2);">📊</div>
        全国运营体系建设
      </div>
      <ul class="work-items">
        <li class="work-item"><div class="work-dot"></div><div class="work-text"><strong>IM关黑及优客币方案收集</strong><span class="status-tag status-progress">推进中</span><br>优客币方案完成12城（未完成9城），IM关黑规则完成9城（未完成12城），重点跟进巴中、南宁、遵义、习水、昆明、广州、兰州西</div></li>
      </ul>
    </div>

    <div class="work-card">
      <div class="work-card-title">
        <div class="work-icon" style="background:rgba(255,184,0,0.2);">💰</div>
        优客币体系推广
      </div>
      <ul class="work-items">
        <li class="work-item"><div class="work-dot work-dot-gold"></div><div class="work-text"><strong>4月累计消耗548万</strong><span class="status-tag status-done">创历史新高</span><br>贵阳135.6万、南宁116万、昆明105万领跑，10个城市积极参与，环比3月+59%</div></li>
      </ul>
    </div>

    <div class="work-card">
      <div class="work-card-title">
        <div class="work-icon" style="background:rgba(139,92,246,0.2);">🏗️</div>
        平台功能与数据建设
      </div>'''

new_work_5month = '''<!-- ===== 5月重点工作完成情况 ===== -->
<div class="mb-28">
  <div class="section-title">✅ 5月重点工作完成情况 <span class="badge badge-green">业务策略中心</span></div>
  <div class="work-grid">

    <div class="work-card">
      <div class="work-card-title">
        <div class="work-icon" style="background:rgba(0,155,135,0.2);">🏠</div>
        优卖产品与流程推进
      </div>
      <ul class="work-items">
        <li class="work-item"><div class="work-dot"></div><div class="work-text"><strong>业务流程梳理与需求文档撰写</strong><span class="status-tag status-done">已完成</span><br>牵头梳理从业主签约到管家服务的完整业务流程，明确房源定向推送、线上激励红包、管家后台等功能需求，安排张芃芃和韦秋燕撰写产品需求文档</div></li>
        <li class="work-item"><div class="work-dot"></div><div class="work-text"><strong>优卖业务培训</strong><span class="status-tag status-done">已完成</span><br>作为授课老师参与《优居直营城市优卖业务线上培训》，讲解企微工具使用、房源建群与社群维护标准</div></li>
        <li class="work-item"><div class="work-dot"></div><div class="work-text"><strong>优卖业务改进会</strong><span class="status-tag status-done">已完成</span><br>参加《5月全城优卖业务改进会》，跟进业务优化</div></li>
      </ul>
    </div>

    <div class="work-card">
      <div class="work-card-title">
        <div class="work-icon" style="background:rgba(139,92,246,0.2);">🤝</div>
        MLS全城联卖支持
      </div>
      <ul class="work-items">
        <li class="work-item"><div class="work-dot" style="background:#8B5CF6;"></div><div class="work-text"><strong>MLS项目半月会</strong><span class="status-tag status-done">已完成</span><br>参与《MLS项目半月会》，汇报项目提报需求及联卖系统规划</div></li>
        <li class="work-item"><div class="work-dot" style="background:#8B5CF6;"></div><div class="work-text"><strong>平台潜客共享功能上线</strong><span class="status-tag status-done">已完成</span><br>宣布"平台潜客共享至MLS门店"功能上线，发布平台潜客开通提报表供各城市填写</div></li>
        <li class="work-item"><div class="work-dot" style="background:#8B5CF6;"></div><div class="work-text"><strong>北京MLS项目支持</strong><span class="status-tag status-progress">进行中</span><br>将"支持北京MLS"列为重点工作，提供数据与工具支持</div></li>
      </ul>
    </div>

    <div class="work-card">
      <div class="work-card-title">
        <div class="work-icon" style="background:rgba(59,130,246,0.2);">🤖</div>
        AI工作流与数据自动化
      </div>
      <ul class="work-items">
        <li class="work-item"><div class="work-dot" style="background:var(--blue);"></div><div class="work-text"><strong>MCP工具升级与发布</strong><span class="status-tag status-done">已完成</span><br>测试并确认MCP工具模型配置，正式发布yjzf-mcp 0.3.0版本及配套Skill文档，支持优卖好房、新房佣金等明细导出</div></li>
        <li class="work-item"><div class="work-dot" style="background:var(--blue);"></div><div class="work-text"><strong>数据看板与自动化部署</strong><span class="status-tag status-done">已完成</span><br>部署南宁C端绑定、新房数据等向Uclaw的自动转换，搭建"24城业务数据概览"仪表盘</div></li>
        <li class="work-item"><div class="work-dot" style="background:var(--blue);"></div><div class="work-text"><strong>数据自动化稳定性关注</strong><span class="status-tag status-progress">持续跟进</span><br>关注MCP商机明细导出需求，确保数据自动化稳定性</div></li>
      </ul>
    </div>

    <div class="work-card">
      <div class="work-card-title">
        <div class="work-icon" style="background:rgba(255,184,0,0.2);">👥</div>
        团队管理与业务支持
      </div>
      <ul class="work-items">
        <li class="work-item"><div class="work-dot work-dot-gold"></div><div class="work-text"><strong>述职与汇报安排</strong><span class="status-tag status-done">已完成</span><br>组织团队准备《平台业务线5月月度述职会》汇报材料，指定王冬梅汇总张芃芃、廖彬坚的工作材料</div></li>
        <li class="work-item"><div class="work-dot work-dot-gold"></div><div class="work-text"><strong>市场活动与广告投放</strong><span class="status-tag status-done">已完成</span><br>推进优客币兑换广告位/安币/端口落地（深圳、佛山、南宁等），组织贵阳/昆明毕业季活动、习水红包活动</div></li>
        <li class="work-item"><div class="work-dot work-dot-gold"></div><div class="work-text"><strong>跨部门沟通与支持</strong><span class="status-tag status-done">已完成</span><br>与IT部门沟通系统开发（MCP工具、企业微信房源分享功能），支持北京MLS及城市流量运营工作</div></li>
      </ul>
    </div>

    <div class="work-card">
      <div class="work-card-title">
        <div class="work-icon" style="background:rgba(0,155,135,0.2);">🎯</div>
        项目会议与对外讲解
      </div>
      <ul class="work-items">
        <li class="work-item"><div class="work-dot"></div><div class="work-text"><strong>培训与讲解</strong><span class="status-tag status-done">已完成</span><br>在泸州进行培训后，向李波索要MLS海报与文案，用于发朋友圈进行对外推广</div></li>
        <li class="work-item"><div class="work-dot"></div><div class="work-text"><strong>参与项目启动会</strong><span class="status-tag status-done">已完成</span><br>参加《"优居北京店·户晓计划"项目启动会》</div></li>
      </ul>
    </div>'''

content = content.replace(old_work_4month, new_work_5month)

print("✓ 5月重点工作完成情况更新完成")

# 2. 修改5月重点工作安排 → 6月重点工作安排
content = content.replace(
    '<!-- ===== 5月重点工作安排 ===== -->',
    '<!-- ===== 6月重点工作安排 ===== -->'
)
content = content.replace(
    '<div class="section-title">📋 5月重点工作安排 <span class="badge badge-purple">规划</span></div>',
    '<div class="section-title">📋 6月重点工作安排 <span class="badge badge-purple">规划</span></div>'
)

print("✓ 6月重点工作安排标题修改完成")

# 3. 修改5月重点项目推进 → 6月重点项目推进
content = content.replace(
    '<!-- ===== 5月重点项目推进 ===== -->',
    '<!-- ===== 6月重点项目推进 ===== -->'
)
content = content.replace(
    '<div class="section-title">🚀 5月重点项目推进 <span class="badge badge-gold">关键项目</span></div>',
    '<div class="section-title">🚀 6月重点项目推进 <span class="badge badge-gold">关键项目</span></div>'
)

# 更新重点项目内容
old_projects = '''    <div class="april-card" style="--top-color:var(--green);">
      <div class="april-num">01</div>
      <div class="april-title">优客币体系深化</div>
      <div class="april-desc">持续推动优客币消耗，目标6月消耗600万，重点城市贵阳、南宁、昆明、巴中、绵阳</div>
      <div class="april-target">
        <div class="april-target-label">目标</div>
        <div class="april-target-val">6月消耗600万</div>
      </div>
      <div class="april-person">
        <span class="april-person-tag">王冬梅</span>
        <span class="april-person-tag">莫长君</span>
      </div>
    </div>

    <div class="april-card" style="--top-color:var(--gold);">
      <div class="april-num">02</div>
      <div class="april-title">IM响应率提升</div>
      <div class="april-desc">优化IM关黑规则，推动未完成城市落地，目标6月响应率提升至42%</div>
      <div class="april-target">
        <div class="april-target-label">目标</div>
        <div class="april-target-val">响应率42%</div>
      </div>
      <div class="april-person">
        <span class="april-person-tag">张芃芃</span>
        <span class="april-person-tag">莫长君</span>
      </div>
    </div>

    <div class="april-card" style="--top-color:var(--blue);">
      <div class="april-num">03</div>
      <div class="april-title">业主绑定率提升</div>
      <div class="april-desc">推动业主绑定功能优化，提升绑定率，目标6月绑定率提升至15%</div>
      <div class="april-target">
        <div class="april-target-label">目标</div>
        <div class="april-target-val">绑定率15%</div>
      </div>
      <div class="april-person">
        <span class="april-person-tag">廖彬坚</span>
        <span class="april-person-tag">李治能</span>
      </div>
    </div>'''

new_projects = '''    <div class="april-card" style="--top-color:var(--green);">
      <div class="april-num">01</div>
      <div class="april-title">效率变革部AI的推进</div>
      <div class="april-desc">推广yjzf-mcp工具使用，扩展数据自动化范围，优化AI工作流，提升团队数据处理效率</div>
      <div class="april-target">
        <div class="april-target-label">目标</div>
        <div class="april-target-val">数据自动化覆盖率80%</div>
      </div>
      <div class="april-person">
        <span class="april-person-tag">李治能</span>
        <span class="april-person-tag">王冬梅</span>
      </div>
    </div>

    <div class="april-card" style="--top-color:var(--gold);">
      <div class="april-num">02</div>
      <div class="april-title">流量项目的推进</div>
      <div class="april-desc">持续优化流量运营策略，推动用户增长，提升活跃用户数和商机转化率</div>
      <div class="april-target">
        <div class="april-target-label">目标</div>
        <div class="april-target-val">活跃用户提升待设定%</div>
      </div>
      <div class="april-person">
        <span class="april-person-tag">莫长君</span>
        <span class="april-person-tag">张芃芃</span>
      </div>
    </div>

    <div class="april-card" style="--top-color:var(--blue);">
      <div class="april-num">03</div>
      <div class="april-title">MLS产品需求的推进</div>
      <div class="april-desc">推动MLS产品功能开发，支持北京MLS项目，组织MLS模式培训，建立数据看板</div>
      <div class="april-target">
        <div class="april-target-label">目标</div>
        <div class="april-target-val">MLS覆盖10个城市</div>
      </div>
      <div class="april-person">
        <span class="april-person-tag">莫长君</span>
        <span class="april-person-tag">王冬梅</span>
      </div>
    </div>'''

content = content.replace(old_projects, new_projects)

print("✓ 6月重点项目推进更新完成")

# 4. 修改5月重点目标预测 → 6月重点目标预测
content = content.replace(
    '<!-- ===== 5月重点目标预测 ===== -->',
    '<!-- ===== 6月重点目标预测 ===== -->'
)
content = content.replace(
    '<div class="section-title">🔮 5月重点目标预测 <span class="badge badge-purple">AI预测</span></div>',
    '<div class="section-title">🔮 6月重点目标预测 <span class="badge badge-purple">AI预测</span></div>'
)

print("✓ 6月重点目标预测标题修改完成")

# 保存v4
with open('/root/.openclaw/workspace/述职报告_2026年5月_冉启荣_完整版_v4.html', 'w', encoding='utf-8') as f:
    f.write(content)

print(f"\n=== 工作部分修改完成 ===")
print(f"新报告已保存: 述职报告_2026年5月_冉启荣_完整版_v4.html")
