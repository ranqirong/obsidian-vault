#!/usr/bin/env python3
"""
UClaw培训课件 - 整合版
结合用户PPT的结构 + 我之前内容的详细场景
品牌：优居绿 #00A651
"""

from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from pptx.enum.shapes import MSO_SHAPE

RgbColor = RGBColor

# 优居品牌色
YOUJU_GREEN = RgbColor(0x00, 0xA6, 0x51)
DARK_GREEN = RgbColor(0x00, 0x8C, 0x44)
LIGHT_GREEN = RgbColor(0xE6, 0xF7, 0xED)
BG_GREEN = RgbColor(0xF5, 0xFA, 0xF7)
TEXT_DARK = RgbColor(0x33, 0x33, 0x33)
TEXT_GRAY = RgbColor(0x66, 0x66, 0x66)
TEXT_LIGHT = RgbColor(0x99, 0x99, 0x99)
WHITE = RgbColor(0xFF, 0xFF, 0xFF)

def set_bg(slide):
    bg = slide.background
    fill = bg.fill
    fill.solid()
    fill.fore_color.rgb = WHITE

def add_title(slide, text, left, top, width, height, size=Pt(36)):
    shape = slide.shapes.add_textbox(left, top, width, height)
    tf = shape.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = text
    p.font.size = size
    p.font.bold = True
    p.font.color.rgb = YOUJU_GREEN
    p.font.name = "Microsoft YaHei"
    return shape

def add_subtitle(slide, text, left, top, width, height, size=Pt(16)):
    shape = slide.shapes.add_textbox(left, top, width, height)
    tf = shape.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = text
    p.font.size = size
    p.font.color.rgb = TEXT_GRAY
    p.font.name = "Microsoft YaHei"
    return shape

def add_body(slide, text, left, top, width, height, size=Pt(14), color=TEXT_DARK):
    shape = slide.shapes.add_textbox(left, top, width, height)
    tf = shape.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = text
    p.font.size = size
    p.font.color.rgb = color
    p.font.name = "Microsoft YaHei"
    return shape

def add_rect(slide, left, top, width, height, fill_color, line_color=None):
    shape = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, left, top, width, height)
    shape.fill.solid()
    shape.fill.fore_color.rgb = fill_color
    if line_color:
        shape.line.color.rgb = line_color
        shape.line.width = Pt(1)
    else:
        shape.line.fill.background()
    return shape

def add_card(slide, left, top, width, height, title, content, icon=""):
    # 阴影
    add_rect(slide, left + Pt(2), top + Pt(2), width, height, RgbColor(0xE0, 0xE0, 0xE0))
    # 主卡片
    add_rect(slide, left, top, width, height, WHITE)
    # 标题
    if title:
        tb = slide.shapes.add_textbox(left + Pt(12), top + Pt(10), width - Pt(24), Pt(28))
        tf = tb.text_frame
        p = tf.paragraphs[0]
        p.text = f"{icon} {title}" if icon else title
        p.font.size = Pt(15)
        p.font.bold = True
        p.font.color.rgb = YOUJU_GREEN
        p.font.name = "Microsoft YaHei"
    # 内容
    if content:
        tb = slide.shapes.add_textbox(left + Pt(12), top + Pt(42), width - Pt(24), height - Pt(54))
        tf = tb.text_frame
        tf.word_wrap = True
        p = tf.paragraphs[0]
        p.text = content
        p.font.size = Pt(11)
        p.font.color.rgb = TEXT_GRAY
        p.font.name = "Microsoft YaHei"

def add_tag(slide, text, left, top):
    w = Inches(2.8)
    h = Pt(22)
    add_rect(slide, left, top, w, h, LIGHT_GREEN, YOUJU_GREEN)
    tb = slide.shapes.add_textbox(left, top, w, h)
    tf = tb.text_frame
    p = tf.paragraphs[0]
    p.text = text
    p.font.size = Pt(10)
    p.font.bold = True
    p.font.color.rgb = DARK_GREEN
    p.font.name = "Microsoft YaHei"
    p.alignment = PP_ALIGN.CENTER

def create_ppt():
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    
    # ===== 第1页：封面 =====
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_bg(slide)
    
    # 大标题
    add_title(slide, "AI时代的房产中介效率革命", Inches(1), Inches(2.5), Inches(11.333), Inches(1), Pt(44))
    add_subtitle(slide, "UClaw（优居虾）全流程提效实践", Inches(1), Inches(3.6), Inches(11.333), Inches(0.6), Pt(22))
    
    # 主讲人信息
    info = slide.shapes.add_textbox(Inches(1), Inches(5), Inches(11.333), Inches(1))
    tf = info.text_frame
    p = tf.paragraphs[0]
    p.text = "主讲：冉启荣  |  优居集团业务策略中心总经理\n2026年6月29日 · 优居集团总部"
    p.font.size = Pt(14)
    p.font.color.rgb = TEXT_GRAY
    p.font.name = "Microsoft YaHei"
    p.alignment = PP_ALIGN.CENTER
    
    # ===== 第2页：议程 =====
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_bg(slide)
    add_title(slide, "今日议程", Inches(0.8), Inches(0.5), Inches(11.733), Inches(0.8), Pt(32))
    add_subtitle(slide, "60分钟讲清楚三件事：UClaw 是什么、能解决什么、如何落地",
                 Inches(0.8), Inches(1.2), Inches(11.733), Inches(0.5), Pt(14))
    
    agenda = [
        ("01", "UClaw 是什么", "与优居ERP、房源、客户、交易系统深度打通的AI智能助手", "10 min"),
        ("02", "能解决什么问题", "房源匹配、客户跟进、数据问答、联卖协作四大高频场景", "30 min"),
        ("03", "如何落地提效", "闭环工作流、真实案例、实施路径与风险边界", "20 min"),
    ]
    
    for i, (num, title, desc, time) in enumerate(agenda):
        top = Inches(2 + i * 1.6)
        # 编号圆圈
        circle = slide.shapes.add_shape(MSO_SHAPE.OVAL, Inches(1), top, Inches(0.8), Inches(0.8))
        circle.fill.solid()
        circle.fill.fore_color.rgb = YOUJU_GREEN
        circle.line.fill.background()
        
        nb = slide.shapes.add_textbox(Inches(1), top + Pt(4), Inches(0.8), Inches(0.8))
        tf = nb.text_frame
        p = tf.paragraphs[0]
        p.text = num
        p.font.size = Pt(20)
        p.font.bold = True
        p.font.color.rgb = WHITE
        p.font.name = "Microsoft YaHei"
        p.alignment = PP_ALIGN.CENTER
        
        # 标题
        tb = slide.shapes.add_textbox(Inches(2), top, Inches(8), Inches(0.4))
        tf = tb.text_frame
        p = tf.paragraphs[0]
        p.text = title
        p.font.size = Pt(20)
        p.font.bold = True
        p.font.color.rgb = TEXT_DARK
        p.font.name = "Microsoft YaHei"
        
        # 描述
        tb = slide.shapes.add_textbox(Inches(2), top + Inches(0.4), Inches(8), Inches(0.6))
        tf = tb.text_frame
        tf.word_wrap = True
        p = tf.paragraphs[0]
        p.text = desc
        p.font.size = Pt(12)
        p.font.color.rgb = TEXT_GRAY
        p.font.name = "Microsoft YaHei"
        
        # 时间
        tb = slide.shapes.add_textbox(Inches(10.5), top + Pt(10), Inches(2), Inches(0.4))
        tf = tb.text_frame
        p = tf.paragraphs[0]
        p.text = time
        p.font.size = Pt(14)
        p.font.color.rgb = YOUJU_GREEN
        p.font.name = "Microsoft YaHei"
    
    # ===== 第3页：为什么是现在 =====
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_bg(slide)
    add_tag(slide, "趋势洞察", Inches(0.8), Inches(0.5))
    add_title(slide, "为什么是现在？", Inches(0.8), Inches(1), Inches(11.733), Inches(0.8), Pt(32))
    add_subtitle(slide, "房产中介行业正在经历三个不可逆的变化", Inches(0.8), Inches(1.7), Inches(11.733), Inches(0.4), Pt(14))
    
    trends = [
        ("🤖", "AI 能力成熟", "大模型从'玩具'变成'工具'，对话式交互门槛大幅降低"),
        ("📊", "数据已经在线", "ERP、房源、客户、交易系统沉淀了海量可用数据"),
        ("⚡", "效率竞争加剧", "客户响应速度、房源匹配精度决定成交转化率"),
    ]
    
    for i, (icon, title, desc) in enumerate(trends):
        left = Inches(0.8 + i * 4.2)
        add_card(slide, left, Inches(2.5), Inches(3.9), Inches(2.2), title, desc, icon)
    
    # 结论
    conclusion = slide.shapes.add_textbox(Inches(0.8), Inches(5.2), Inches(11.733), Inches(1.5))
    tf = conclusion.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = "结论：现在不是'要不要用 AI'，而是'如何让 AI 真正嵌入业务流程'。"
    p.font.size = Pt(16)
    p.font.bold = True
    p.font.color.rgb = YOUJU_GREEN
    p.font.name = "Microsoft YaHei"
    p.alignment = PP_ALIGN.CENTER
    
    # ===== 第4页：行业痛点 =====
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_bg(slide)
    add_tag(slide, "痛点分析", Inches(0.8), Inches(0.5))
    add_title(slide, "房产中介的日常：为什么总被琐事困住？", Inches(0.8), Inches(1), Inches(11.733), Inches(0.8), Pt(28))
    add_subtitle(slide, "不是人不努力，而是工具没有跟上业务节奏", Inches(0.8), Inches(1.7), Inches(11.733), Inches(0.4), Pt(14))
    
    pains = [
        ("🔍", "找房效率低", "30 min/组", "房源信息分散，手动筛选耗时，匹配精准度不稳定"),
        ("📞", "跟进易遗漏", "遗漏率 40%", "客户量大、节点多，跟进提醒靠记忆，容易错失商机"),
        ("📊", "数据汇总慢", "3 天/份", "日报/月报靠手工粘贴，数据收集动辄 2-3 天"),
        ("🤝", "联卖协同难", "匹配低 50%", "跨店房源客源割裂，匹配低效，分佣核算复杂"),
    ]
    
    for i, (icon, title, metric, desc) in enumerate(pains):
        row = i // 2
        col = i % 2
        left = Inches(0.8 + col * 6.2)
        top = Inches(2.3 + row * 2.3)
        
        add_card(slide, left, top, Inches(5.8), Inches(2), title, f"{metric}\n{desc}", icon)
    
    # ===== 第5页：UClaw是什么 =====
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_bg(slide)
    add_tag(slide, "产品定义", Inches(0.8), Inches(0.5))
    add_title(slide, "UClaw 是什么？", Inches(0.8), Inches(1), Inches(11.733), Inches(0.8), Pt(32))
    add_subtitle(slide, "一句话：与优居内部系统深度打通的业务 AI 超级入口", Inches(0.8), Inches(1.7), Inches(11.733), Inches(0.4), Pt(14))
    
    # 核心定义框
    box = add_rect(slide, Inches(1), Inches(2.5), Inches(11.333), Inches(1.5), LIGHT_GREEN, YOUJU_GREEN)
    tb = slide.shapes.add_textbox(Inches(1.5), Inches(2.7), Inches(10.333), Inches(1.1))
    tf = tb.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = "UClaw 是优居集团面向房产经纪业务打造的 AI 智能助手。可以理解为：\n• 与优居 ERP、房源、客户、交易系统深度打通\n• 用自然语言对话即可调用业务数据与流程\n• 从'查询工具'升级为'业务闭环执行助手'"
    p.font.size = Pt(13)
    p.font.color.rgb = DARK_GREEN
    p.font.name = "Microsoft YaHei"
    p.line_spacing = 1.4
    
    # 三个特点
    features = [
        ("💬", "对话即办公", "自然语言交互，零学习成本"),
        ("🔗", "系统全打通", "ERP/房源/客户/交易一体化"),
        ("🔄", "业务闭环", "从查询到执行全流程覆盖"),
    ]
    
    for i, (icon, title, desc) in enumerate(features):
        left = Inches(0.8 + i * 4.2)
        add_card(slide, left, Inches(4.5), Inches(3.9), Inches(1.8), title, desc, icon)
    
    # ===== 第6页：通用AI vs 业务AI =====
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_bg(slide)
    add_tag(slide, "差异化定位", Inches(0.8), Inches(0.5))
    add_title(slide, "通用 AI vs 业务 AI：UClaw 差在哪里？", Inches(0.8), Inches(1), Inches(11.733), Inches(0.8), Pt(28))
    add_subtitle(slide, "不是替代通用 AI，而是把 AI 接进优居业务系统", Inches(0.8), Inches(1.7), Inches(11.733), Inches(0.4), Pt(14))
    
    # 左侧：通用AI
    add_rect(slide, Inches(0.8), Inches(2.3), Inches(5.5), Inches(4), RgbColor(0xF5, 0xF5, 0xF5))
    tb = slide.shapes.add_textbox(Inches(1), Inches(2.5), Inches(5.1), Inches(0.5))
    tf = tb.text_frame
    p = tf.paragraphs[0]
    p.text = "❌ 通用 AI（如 ChatGPT）"
    p.font.size = Pt(16)
    p.font.bold = True
    p.font.color.rgb = RgbColor(0x99, 0x99, 0x99)
    p.font.name = "Microsoft YaHei"
    
    general = [
        "• 不懂优居的业务流程",
        "• 无法访问优居的内部数据",
        "• 不能执行优居的系统操作",
        "• 回答通用但不够精准",
    ]
    tb = slide.shapes.add_textbox(Inches(1), Inches(3.2), Inches(5.1), Inches(2.5))
    tf = tb.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = "\n".join(general)
    p.font.size = Pt(12)
    p.font.color.rgb = TEXT_GRAY
    p.font.name = "Microsoft YaHei"
    p.line_spacing = 1.5
    
    # 右侧：UClaw业务AI
    add_rect(slide, Inches(7), Inches(2.3), Inches(5.5), Inches(4), LIGHT_GREEN)
    tb = slide.shapes.add_textbox(Inches(7.2), Inches(2.5), Inches(5.1), Inches(0.5))
    tf = tb.text_frame
    p = tf.paragraphs[0]
    p.text = "✅ UClaw 业务 AI"
    p.font.size = Pt(16)
    p.font.bold = True
    p.font.color.rgb = YOUJU_GREEN
    p.font.name = "Microsoft YaHei"
    
    uclaw = [
        "• 深度理解优居业务流程",
        "• 实时访问房源/客户/交易数据",
        "• 直接操作系统执行任务",
        "• 回答精准且可执行",
    ]
    tb = slide.shapes.add_textbox(Inches(7.2), Inches(3.2), Inches(5.1), Inches(2.5))
    tf = tb.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = "\n".join(uclaw)
    p.font.size = Pt(12)
    p.font.color.rgb = DARK_GREEN
    p.font.name = "Microsoft YaHei"
    p.line_spacing = 1.5
    
    # ===== 第7页：能力全景 =====
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_bg(slide)
    add_tag(slide, "能力架构", Inches(0.8), Inches(0.5))
    add_title(slide, "UClaw 能力全景：超级入口 + 工具矩阵", Inches(0.8), Inches(1), Inches(11.733), Inches(0.8), Pt(28))
    add_subtitle(slide, "以对话为入口，连接全业务系统", Inches(0.8), Inches(1.7), Inches(11.733), Inches(0.4), Pt(14))
    
    # 中心：UClaw
    center = slide.shapes.add_shape(MSO_SHAPE.OVAL, Inches(5.5), Inches(3), Inches(2.333), Inches(1.5))
    center.fill.solid()
    center.fill.fore_color.rgb = YOUJU_GREEN
    center.line.fill.background()
    
    tb = slide.shapes.add_textbox(Inches(5.5), Inches(3.5), Inches(2.333), Inches(0.5))
    tf = tb.text_frame
    p = tf.paragraphs[0]
    p.text = "UClaw\n超级入口"
    p.font.size = Pt(16)
    p.font.bold = True
    p.font.color.rgb = WHITE
    p.font.name = "Microsoft YaHei"
    p.alignment = PP_ALIGN.CENTER
    
    # 四个能力模块
    modules = [
        ("🏠", "房源匹配", Inches(1.5), Inches(2.5)),
        ("👥", "客户跟进", Inches(9.5), Inches(2.5)),
        ("📊", "数据问答", Inches(1.5), Inches(4.5)),
        ("🤝", "联卖协作", Inches(9.5), Inches(4.5)),
    ]
    
    for icon, title, left, top in modules:
        add_card(slide, left, top, Inches(2.5), Inches(1.5), title, "自然语言调用", icon)
    
    # ===== 第8-11页：四大场景演示 =====
    scenarios = [
        ("场景 ①", "智能房源匹配", 
         "客户需求一句话，AI 秒级配盘 + 自动生成带看方案",
         "客户：想找青秀区三房，预算100万，近地铁\nUClaw：为您匹配到5套房源——\n1. XX花园 89㎡ 98万 地铁500米\n2. XX苑 95㎡ 102万 地铁800米\n...\n已生成带看路线，预计用时2小时"),
        
        ("场景 ②", "客户跟进自动化", 
         "从'人盯人'到'AI 自动提醒 + 推荐话术'",
         "UClaw：提醒！客户【张先生】看房后3天未跟进\n建议跟进话术：\n'张先生您好，上次看的XX花园那套还在，最近有2组客户也在关注，您考虑得怎么样了？'\n点击发送 → 自动记录跟进"),
        
        ("场景 ③", "经营数据秒查秒答", 
         "从'3 天等报告'到'3 分钟出结果'",
         "店长：这个月各门店业绩怎么样？\nUClaw：本月业绩汇总——\n青秀店：38单（目标50单，76%）\n西乡塘店：28单（目标40单，70%）\n江南店：22单（目标35单，63%）\n建议：江南店需加强带看转化"),
        
        ("场景 ④", "联卖协作提效", 
         "跨店房源客源精准匹配，分佣自动核算",
         "经纪人：我有客户想买青秀区三房，有没有其他店的房源？\nUClaw：匹配到3套跨店房源——\n• 西乡塘店：XX花园 95㎡ 105万\n• 江南店：XX苑 88㎡ 98万\n联卖分佣比例已自动计算，确认后推送给对方经纪人"),
    ]
    
    for i, (tag, title, desc, demo) in enumerate(scenarios):
        slide = prs.slides.add_slide(prs.slide_layouts[6])
        set_bg(slide)
        add_tag(slide, "场景演示", Inches(0.8), Inches(0.5))
        add_title(slide, title, Inches(0.8), Inches(1), Inches(11.733), Inches(0.8), Pt(28))
        add_subtitle(slide, desc, Inches(0.8), Inches(1.7), Inches(11.733), Inches(0.4), Pt(14))
        
        # Demo框
        box = add_rect(slide, Inches(0.8), Inches(2.5), Inches(11.733), Inches(3.5), LIGHT_GREEN, YOUJU_GREEN)
        tb = slide.shapes.add_textbox(Inches(1), Inches(2.7), Inches(11.333), Inches(3.1))
        tf = tb.text_frame
        tf.word_wrap = True
        p = tf.paragraphs[0]
        p.text = demo
        p.font.size = Pt(13)
        p.font.color.rgb = DARK_GREEN
        p.font.name = "Microsoft YaHei"
        p.line_spacing = 1.5
        
        # 价值点
        values = [
            ("⏱️", "时间节省", "90%"),
            ("🎯", "精准度提升", "80%"),
            ("😊", "用户体验", "优秀"),
        ]
        for j, (icon, label, value) in enumerate(values):
            left = Inches(1 + j * 4)
            add_card(slide, left, Inches(6.2), Inches(3.5), Inches(0.9), f"{icon} {label}", value)
    
    # ===== 第12页：闭环工作流 =====
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_bg(slide)
    add_tag(slide, "价值落地", Inches(0.8), Inches(0.5))
    add_title(slide, "UClaw 闭环工作流：从需求到成交复盘", Inches(0.8), Inches(1), Inches(11.733), Inches(0.8), Pt(28))
    add_subtitle(slide, "不是替代经纪人，而是让经纪人把时间花在'成交'而非'找资料'", Inches(0.8), Inches(1.7), Inches(11.733), Inches(0.4), Pt(14))
    
    workflow = [
        ("1", "需求输入", "客户说需求"),
        ("2", "AI配盘", "秒级匹配"),
        ("3", "带看执行", "路线规划"),
        ("4", "跟进提醒", "自动触发"),
        ("5", "成交复盘", "数据沉淀"),
    ]
    
    for i, (num, title, desc) in enumerate(workflow):
        left = Inches(0.8 + i * 2.5)
        
        # 步骤圆圈
        circle = slide.shapes.add_shape(MSO_SHAPE.OVAL, left + Inches(0.8), Inches(3), Inches(0.8), Inches(0.8))
        circle.fill.solid()
        circle.fill.fore_color.rgb = YOUJU_GREEN
        circle.line.fill.background()
        
        nb = slide.shapes.add_textbox(left + Inches(0.8), Inches(3.1), Inches(0.8), Inches(0.6))
        tf = nb.text_frame
        p = tf.paragraphs[0]
        p.text = num
        p.font.size = Pt(18)
        p.font.bold = True
        p.font.color.rgb = WHITE
        p.font.name = "Microsoft YaHei"
        p.alignment = PP_ALIGN.CENTER
        
        # 标题
        tb = slide.shapes.add_textbox(left, Inches(4), Inches(2.5), Inches(0.4))
        tf = tb.text_frame
        p = tf.paragraphs[0]
        p.text = title
        p.font.size = Pt(14)
        p.font.bold = True
        p.font.color.rgb = TEXT_DARK
        p.font.name = "Microsoft YaHei"
        p.alignment = PP_ALIGN.CENTER
        
        # 描述
        tb = slide.shapes.add_textbox(left, Inches(4.4), Inches(2.5), Inches(0.6))
        tf = tb.text_frame
        p = tf.paragraphs[0]
        p.text = desc
        p.font.size = Pt(11)
        p.font.color.rgb = TEXT_GRAY
        p.font.name = "Microsoft YaHei"
        p.alignment = PP_ALIGN.CENTER
        
        # 箭头
        if i < len(workflow) - 1:
            arrow = slide.shapes.add_shape(MSO_SHAPE.RIGHT_ARROW, left + Inches(1.7), Inches(3.3), Inches(0.6), Inches(0.2))
            arrow.fill.solid()
            arrow.fill.fore_color.rgb = YOUJU_GREEN
            arrow.line.fill.background()
    
    # ===== 第13页：效率对比 =====
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_bg(slide)
    add_tag(slide, "价值落地", Inches(0.8), Inches(0.5))
    add_title(slide, "效率对比：用 UClaw 前后发生了什么变化？", Inches(0.8), Inches(1), Inches(11.733), Inches(0.8), Pt(28))
    
    comparisons = [
        ("场景", "用之前", "用之后", "提效"),
        ("房源匹配", "30分钟手动筛选", "3秒AI匹配", "99%"),
        ("客户跟进", "遗漏率40%", "自动提醒0遗漏", "100%"),
        ("数据查询", "3天等报告", "3分钟出结果", "98%"),
        ("联卖协作", "匹配率50%", "精准匹配90%", "80%"),
        ("日报汇总", "2小时手工粘贴", "自动生成", "95%"),
    ]
    
    row_h = Inches(0.6)
    col_ws = [Inches(2), Inches(3.5), Inches(3.5), Inches(2)]
    start_y = Inches(2.2)
    
    for row_idx, row_data in enumerate(comparisons):
        y = start_y + row_idx * row_h
        x = Inches(0.8)
        
        for col_idx, cell_text in enumerate(row_data):
            w = col_ws[col_idx]
            
            if row_idx == 0:
                bg = YOUJU_GREEN
                tc = WHITE
            else:
                bg = WHITE if row_idx % 2 == 0 else LIGHT_GREEN
                tc = TEXT_DARK
            
            cell = add_rect(slide, x, y, w - Pt(2), row_h - Pt(2), bg)
            tb = slide.shapes.add_textbox(x + Pt(8), y + Pt(4), w - Pt(16), row_h - Pt(8))
            tf = tb.text_frame
            tf.word_wrap = True
            p = tf.paragraphs[0]
            p.text = cell_text
            p.font.size = Pt(10 if row_idx == 0 else 11)
            p.font.bold = (row_idx == 0)
            p.font.color.rgb = tc
            p.font.name = "Microsoft YaHei"
            
            x += w
    
    # ===== 第14页：真实案例 =====
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_bg(slide)
    add_tag(slide, "价值落地", Inches(0.8), Inches(0.5))
    add_title(slide, "真实案例：某城市门店如何用好 UClaw", Inches(0.8), Inches(1), Inches(11.733), Inches(0.8), Pt(28))
    add_subtitle(slide, "南宁试点门店，10 名经纪人，3 个月实践数据", Inches(0.8), Inches(1.7), Inches(11.733), Inches(0.4), Pt(14))
    
    # 案例框
    box = add_rect(slide, Inches(1), Inches(2.5), Inches(11.333), Inches(3.5), LIGHT_GREEN)
    
    case_content = """试点背景：
• 门店：南宁青秀店
• 规模：10名经纪人
• 周期：3个月（2026年3-5月）

关键成果：
✓ 房源匹配时间：30分钟 → 3分钟（效率提升90%）
✓ 客户跟进遗漏率：40% → 5%（降低87%）
✓ 数据报表产出时间：3天 → 3分钟（效率提升98%）
✓ 经纪人满意度：92%（认为UClaw显著提升了工作效率）

典型反馈：
"以前找房源要翻好几个系统，现在一句话就搞定，省下来的时间可以多带看2组客户。" —— 经纪人小李"""
    
    tb = slide.shapes.add_textbox(Inches(1.5), Inches(2.7), Inches(10.333), Inches(3.1))
    tf = tb.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = case_content
    p.font.size = Pt(12)
    p.font.color.rgb = DARK_GREEN
    p.font.name = "Microsoft YaHei"
    p.line_spacing = 1.4
    
    # ===== 第15页：落地四步法 =====
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_bg(slide)
    add_tag(slide, "价值落地", Inches(0.8), Inches(0.5))
    add_title(slide, "如何开始：UClaw 落地四步法", Inches(0.8), Inches(1), Inches(11.733), Inches(0.8), Pt(28))
    add_subtitle(slide, "从系统接入到规模化推广的最短路径", Inches(0.8), Inches(1.7), Inches(11.733), Inches(0.4), Pt(14))
    
    steps = [
        ("01", "系统接入", "1周", "完成UClaw与ERP、房源、客户系统的数据对接"),
        ("02", "试点验证", "2周", "选择1-2家门店试点，收集反馈，优化场景"),
        ("03", "培训推广", "1周", "制作操作手册，开展全员培训"),
        ("04", "规模化应用", "持续", "全公司推广，持续迭代优化"),
    ]
    
    for i, (num, title, time, desc) in enumerate(steps):
        top = Inches(2.3 + i * 1.2)
        
        # 编号
        circle = slide.shapes.add_shape(MSO_SHAPE.OVAL, Inches(1), top, Inches(0.7), Inches(0.7))
        circle.fill.solid()
        circle.fill.fore_color.rgb = YOUJU_GREEN
        circle.line.fill.background()
        
        nb = slide.shapes.add_textbox(Inches(1), top + Pt(6), Inches(0.7), Inches(0.6))
        tf = nb.text_frame
        p = tf.paragraphs[0]
        p.text = num
        p.font.size = Pt(16)
        p.font.bold = True
        p.font.color.rgb = WHITE
        p.font.name = "Microsoft YaHei"
        p.alignment = PP_ALIGN.CENTER
        
        # 标题和时间
        tb = slide.shapes.add_textbox(Inches(2), top, Inches(3), Inches(0.4))
        tf = tb.text_frame
        p = tf.paragraphs[0]
        p.text = title
        p.font.size = Pt(18)
        p.font.bold = True
        p.font.color.rgb = TEXT_DARK
        p.font.name = "Microsoft YaHei"
        
        tb = slide.shapes.add_textbox(Inches(5), top + Pt(4), Inches(1.5), Inches(0.4))
        tf = tb.text_frame
        p = tf.paragraphs[0]
        p.text = time
        p.font.size = Pt(14)
        p.font.color.rgb = YOUJU_GREEN
        p.font.name = "Microsoft YaHei"
        
        # 描述
        tb = slide.shapes.add_textbox(Inches(2), top + Inches(0.4), Inches(10), Inches(0.6))
        tf = tb.text_frame
        p = tf.paragraphs[0]
        p.text = desc
        p.font.size = Pt(12)
        p.font.color.rgb = TEXT_GRAY
        p.font.name = "Microsoft YaHei"
    
    # ===== 第16页：AI边界 =====
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_bg(slide)
    add_tag(slide, "价值落地", Inches(0.8), Inches(0.5))
    add_title(slide, "AI 不是万能的：UClaw 的边界与正确用法", Inches(0.8), Inches(1), Inches(11.733), Inches(0.8), Pt(28))
    add_subtitle(slide, "明确 AI 能做什么、不能做什么，避免过度期待", Inches(0.8), Inches(1.7), Inches(11.733), Inches(0.4), Pt(14))
    
    boundaries = [
        ("✅", "AI 擅长的", [
            "• 数据查询与汇总",
            "• 标准化文案生成",
            "• 定时提醒与推送",
            "• 信息匹配与推荐",
        ], YOUJU_GREEN),
        ("❌", "AI 不擅长的", [
            "• 复杂谈判策略",
            "• 人情世故判断",
            "• 最终决策责任",
            "• 情感深度沟通",
        ], RgbColor(0xEF, 0x44, 0x44)),
        ("⚠️", "需要人机协作的", [
            "• 重要客户谈判（AI提供数据，人做决策）",
            "• 复杂纠纷处理（AI查政策，人做判断）",
            "• 个性化服务设计（AI给建议，人做定制）",
        ], RgbColor(0xF5, 0x9E, 0x0B)),
    ]
    
    for i, (icon, title, items, color) in enumerate(boundaries):
        left = Inches(0.8 + i * 4.2)
        top = Inches(2.5)
        
        add_card(slide, left, top, Inches(3.9), Inches(3.5), title, "\n".join(items), icon)
    
    # ===== 第17页：成功关键 =====
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_bg(slide)
    add_tag(slide, "价值落地", Inches(0.8), Inches(0.5))
    add_title(slide, "成功关键因素：为什么有的门店用得好？", Inches(0.8), Inches(1), Inches(11.733), Inches(0.8), Pt(28))
    add_subtitle(slide, "AI 工具落地，技术只是 30%，组织与习惯占 70%", Inches(0.8), Inches(1.7), Inches(11.733), Inches(0.4), Pt(14))
    
    factors = [
        ("👨‍💼", "店长带头用", "店长自己先用起来，形成示范效应"),
        ("🎯", "从痛点切入", "不要追求全场景，先解决最痛的1-2个点"),
        ("📚", "持续培训", "新员工入职即培训，老员工定期复盘"),
        ("🔄", "反馈迭代", "收集使用反馈，持续优化场景和话术"),
    ]
    
    for i, (icon, title, desc) in enumerate(factors):
        row = i // 2
        col = i % 2
        left = Inches(0.8 + col * 6.2)
        top = Inches(2.5 + row * 2.3)
        add_card(slide, left, top, Inches(5.8), Inches(2), title, desc, icon)
    
    # ===== 第18页：工作坊 =====
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_bg(slide)
    add_tag(slide, "互动环节", Inches(0.8), Inches(0.5))
    add_title(slide, "工作坊：你的门店可以怎么用 UClaw？", Inches(0.8), Inches(1), Inches(11.733), Inches(0.8), Pt(28))
    add_subtitle(slide, "请思考以下问题，稍后我们一起讨论", Inches(0.8), Inches(1.7), Inches(11.733), Inches(0.4), Pt(14))
    
    questions = [
        "1. 你最希望 UClaw 帮你解决哪个业务场景？",
        "2. 你所在的门店目前最大的效率瓶颈是什么？",
        "3. 如果 UClaw 能帮你每天省 1 小时，你会把这部分时间用在什么上？",
        "4. 你觉得推行 UClaw 最大的阻力会是什么？",
    ]
    
    box = add_rect(slide, Inches(1), Inches(2.8), Inches(11.333), Inches(3.5), LIGHT_GREEN)
    tb = slide.shapes.add_textbox(Inches(1.5), Inches(3), Inches(10.333), Inches(3.1))
    tf = tb.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = "\n\n".join(questions)
    p.font.size = Pt(14)
    p.font.color.rgb = DARK_GREEN
    p.font.name = "Microsoft YaHei"
    p.line_spacing = 1.8
    
    tip = slide.shapes.add_textbox(Inches(0.8), Inches(6.5), Inches(11.733), Inches(0.5))
    tf = tip.text_frame
    p = tf.paragraphs[0]
    p.text = "💡 提示：稍后分组讨论，每组选一个场景，讨论如何用 UClaw 提效"
    p.font.size = Pt(13)
    p.font.color.rgb = YOUJU_GREEN
    p.font.name = "Microsoft YaHei"
    p.alignment = PP_ALIGN.CENTER
    
    # ===== 第19页：总结金句 =====
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_bg(slide)
    
    quote = slide.shapes.add_textbox(Inches(1), Inches(2.5), Inches(11.333), Inches(1.5))
    tf = quote.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = "UClaw 不是让经纪人变少，\n而是让每位经纪人把时间花在更重要的事情上。"
    p.font.size = Pt(32)
    p.font.bold = True
    p.font.color.rgb = YOUJU_GREEN
    p.font.name = "Microsoft YaHei"
    p.alignment = PP_ALIGN.CENTER
    
    keywords = slide.shapes.add_textbox(Inches(1), Inches(4.5), Inches(11.333), Inches(0.8))
    tf = keywords.text_frame
    p = tf.paragraphs[0]
    p.text = "找房更快 · 跟进更准 · 数据更清 · 协作更顺"
    p.font.size = Pt(20)
    p.font.color.rgb = TEXT_GRAY
    p.font.name = "Microsoft YaHei"
    p.alignment = PP_ALIGN.CENTER
    
    # ===== 第20页：致谢 =====
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_bg(slide)
    
    title = slide.shapes.add_textbox(Inches(1), Inches(2.8), Inches(11.333), Inches(1))
    tf = title.text_frame
    p = tf.paragraphs[0]
    p.text = "感谢聆听"
    p.font.size = Pt(48)
    p.font.bold = True
    p.font.color.rgb = YOUJU_GREEN
    p.font.name = "Microsoft YaHei"
    p.alignment = PP_ALIGN.CENTER
    
    speaker = slide.shapes.add_textbox(Inches(1), Inches(4.2), Inches(11.333), Inches(1.5))
    tf = speaker.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = "主讲人：冉启荣\n优居集团业务策略中心总经理\n\nUClaw（优居虾）· 让 AI 真正嵌入业务流程"
    p.font.size = Pt(16)
    p.font.color.rgb = TEXT_GRAY
    p.font.name = "Microsoft YaHei"
    p.alignment = PP_ALIGN.CENTER
    p.line_spacing = 1.5
    
    # 保存
    output_path = "/root/.openclaw/workspace/presentation/UClaw_AI培训_整合版.pptx"
    prs.save(output_path)
    print(f"PPT已生成: {output_path}")
    print(f"总页数: {len(prs.slides)}")
    
    return output_path

if __name__ == "__main__":
    create_ppt()
