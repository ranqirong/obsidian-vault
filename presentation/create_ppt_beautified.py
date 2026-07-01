#!/usr/bin/env python3
"""
UClaw培训课件PPT - 视觉美化版
设计原则：
- 优居品牌色 #00A651
- 现代扁平化设计
- 视觉层次清晰
- 专业商务风格
"""

from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE
from pptx.oxml.ns import nsmap
from pptx.oxml import parse_xml
import os

RgbColor = RGBColor

# 优居品牌色
YOUJU_GREEN = RgbColor(0x00, 0xA6, 0x51)
YOUJU_GREEN_DARK = RgbColor(0x00, 0x8C, 0x44)
YOUJU_GREEN_LIGHT = RgbColor(0xE6, 0xF7, 0xED)
YOUJU_GREEN_BG = RgbColor(0xF0, 0xF9, 0xF4)
WHITE = RgbColor(0xFF, 0xFF, 0xFF)
TEXT_PRIMARY = RgbColor(0x1A, 0x1A, 0x1A)
TEXT_SECONDARY = RgbColor(0x66, 0x66, 0x66)
TEXT_LIGHT = RgbColor(0x99, 0x99, 0x99)
BG_GRAY = RgbColor(0xF5, 0xF5, 0xF5)
ACCENT_ORANGE = RgbColor(0xFF, 0x95, 0x00)

def add_title_shape(slide, text, left, top, width, height, font_size=Pt(36), bold=True, color=TEXT_PRIMARY):
    shape = slide.shapes.add_textbox(left, top, width, height)
    tf = shape.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = text
    p.font.size = font_size
    p.font.bold = bold
    p.font.color.rgb = color
    p.font.name = "Microsoft YaHei"
    return shape

def add_body_text(slide, text, left, top, width, height, font_size=Pt(14), color=TEXT_SECONDARY, align=PP_ALIGN.LEFT):
    shape = slide.shapes.add_textbox(left, top, width, height)
    tf = shape.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = text
    p.font.size = font_size
    p.font.color.rgb = color
    p.font.name = "Microsoft YaHei"
    p.alignment = align
    return shape

def add_rounded_rect(slide, left, top, width, height, fill_color, line_color=None, line_width=Pt(0)):
    shape = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, left, top, width, height)
    shape.fill.solid()
    shape.fill.fore_color.rgb = fill_color
    if line_color:
        shape.line.color.rgb = line_color
        shape.line.width = line_width
    else:
        shape.line.fill.background()
    return shape

def add_circle(slide, left, top, width, height, fill_color):
    shape = slide.shapes.add_shape(MSO_SHAPE.OVAL, left, top, width, height)
    shape.fill.solid()
    shape.fill.fore_color.rgb = fill_color
    shape.line.fill.background()
    return shape

def add_icon_text(slide, icon, text, left, top, width, height, icon_size=Pt(24), text_size=Pt(14), color=TEXT_PRIMARY):
    # Icon
    icon_box = slide.shapes.add_textbox(left, top, icon_size, icon_size)
    tf = icon_box.text_frame
    p = tf.paragraphs[0]
    p.text = icon
    p.font.size = icon_size
    p.alignment = PP_ALIGN.CENTER
    
    # Text
    text_box = slide.shapes.add_textbox(left + icon_size + Pt(8), top, width - icon_size - Pt(8), height)
    tf = text_box.text_frame
    p = tf.paragraphs[0]
    p.text = text
    p.font.size = text_size
    p.font.color.rgb = color
    p.font.name = "Microsoft YaHei"

def create_ppt():
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    
    # ===== 第1页：封面（大幅优化） =====
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    
    # 背景渐变效果（用矩形模拟）
    bg = add_rounded_rect(slide, Inches(0), Inches(0), Inches(13.333), Inches(7.5), YOUJU_GREEN_BG)
    
    # 顶部装饰条
    header_bar = add_rounded_rect(slide, Inches(0), Inches(0), Inches(13.333), Inches(0.15), YOUJU_GREEN)
    
    # 左侧装饰图形
    decor = add_rounded_rect(slide, Inches(-1), Inches(2), Inches(4), Inches(4), YOUJU_GREEN_LIGHT)
    decor.rotation = -15
    
    # 主标题区域 - 白色卡片
    title_card = add_rounded_rect(slide, Inches(1.5), Inches(2), Inches(10.333), Inches(3), WHITE)
    
    # 主标题
    title = slide.shapes.add_textbox(Inches(2), Inches(2.5), Inches(9), Inches(1))
    tf = title.text_frame
    p = tf.paragraphs[0]
    p.text = "AI时代的房产中介效率革命"
    p.font.size = Pt(44)
    p.font.bold = True
    p.font.color.rgb = YOUJU_GREEN
    p.font.name = "Microsoft YaHei"
    p.alignment = PP_ALIGN.CENTER
    
    # 副标题
    subtitle = slide.shapes.add_textbox(Inches(2), Inches(3.6), Inches(9), Inches(0.6))
    tf = subtitle.text_frame
    p = tf.paragraphs[0]
    p.text = "UClaw（优居虾）全流程提效实践"
    p.font.size = Pt(22)
    p.font.color.rgb = TEXT_SECONDARY
    p.font.name = "Microsoft YaHei"
    p.alignment = PP_ALIGN.CENTER
    
    # 分隔线
    line = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(4), Inches(4.4), Inches(5.333), Pt(2))
    line.fill.solid()
    line.fill.fore_color.rgb = YOUJU_GREEN_LIGHT
    line.line.fill.background()
    
    # 主讲人信息
    info = slide.shapes.add_textbox(Inches(2), Inches(4.8), Inches(9), Inches(1.2))
    tf = info.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = "主讲：冉启荣  |  优居集团业务策略中心总经理\n2026年6月29日 · 优居集团总部"
    p.font.size = Pt(14)
    p.font.color.rgb = TEXT_SECONDARY
    p.font.name = "Microsoft YaHei"
    p.alignment = PP_ALIGN.CENTER
    p.line_spacing = 1.5
    
    # 底部装饰条
    footer_bar = add_rounded_rect(slide, Inches(0), Inches(7.35), Inches(13.333), Inches(0.15), YOUJU_GREEN)
    
    # ===== 第2页：议程（卡片式布局） =====
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    bg = add_rounded_rect(slide, Inches(0), Inches(0), Inches(13.333), Inches(7.5), WHITE)
    
    # 页面标题
    add_title_shape(slide, "今日议程", Inches(0.8), Inches(0.4), Inches(11.733), Inches(0.8), Pt(32), True, YOUJU_GREEN)
    add_body_text(slide, "60分钟讲清楚三件事：UClaw 是什么、能解决什么、如何落地", 
                   Inches(0.8), Inches(1.1), Inches(11.733), Inches(0.4), Pt(14), TEXT_SECONDARY)
    
    # 三个议程卡片
    agenda_items = [
        ("01", "UClaw 是什么", "与优居ERP、房源、客户、交易系统深度打通的AI智能助手", "10 min", YOUJU_GREEN),
        ("02", "能解决什么问题", "房源匹配、客户跟进、数据问答、联卖协作四大高频场景", "30 min", ACCENT_ORANGE),
        ("03", "如何落地提效", "闭环工作流、真实案例、四步实施路径与风险边界", "20 min", RgbColor(0x3B, 0x82, 0xF6)),
    ]
    
    for i, (num, title, desc, time, color) in enumerate(agenda_items):
        left = Inches(0.8 + i * 4.2)
        top = Inches(2)
        
        # 卡片背景
        card = add_rounded_rect(slide, left, top, Inches(3.9), Inches(4.5), WHITE, color, Pt(2))
        
        # 顶部色条
        color_bar = add_rounded_rect(slide, left, top, Inches(3.9), Inches(0.15), color)
        
        # 编号圆圈
        circle = add_circle(slide, left + Inches(1.55), top + Inches(0.4), Inches(0.8), Inches(0.8), color)
        num_box = slide.shapes.add_textbox(left + Inches(1.55), top + Inches(0.55), Inches(0.8), Inches(0.5))
        tf = num_box.text_frame
        p = tf.paragraphs[0]
        p.text = num
        p.font.size = Pt(24)
        p.font.bold = True
        p.font.color.rgb = WHITE
        p.font.name = "Microsoft YaHei"
        p.alignment = PP_ALIGN.CENTER
        
        # 标题
        title_box = slide.shapes.add_textbox(left + Pt(12), top + Inches(1.5), Inches(3.9) - Pt(24), Inches(0.5))
        tf = title_box.text_frame
        p = tf.paragraphs[0]
        p.text = title
        p.font.size = Pt(18)
        p.font.bold = True
        p.font.color.rgb = TEXT_PRIMARY
        p.font.name = "Microsoft YaHei"
        
        # 描述
        desc_box = slide.shapes.add_textbox(left + Pt(12), top + Inches(2.1), Inches(3.9) - Pt(24), Inches(1.5))
        tf = desc_box.text_frame
        tf.word_wrap = True
        p = tf.paragraphs[0]
        p.text = desc
        p.font.size = Pt(12)
        p.font.color.rgb = TEXT_SECONDARY
        p.font.name = "Microsoft YaHei"
        p.line_spacing = 1.4
        
        # 时间标签
        time_bg = add_rounded_rect(slide, left + Inches(1.2), top + Inches(3.8), Inches(1.5), Inches(0.4), color)
        time_box = slide.shapes.add_textbox(left + Inches(1.2), top + Inches(3.85), Inches(1.5), Inches(0.3))
        tf = time_box.text_frame
        p = tf.paragraphs[0]
        p.text = time
        p.font.size = Pt(14)
        p.font.bold = True
        p.font.color.rgb = WHITE
        p.font.name = "Microsoft YaHei"
        p.alignment = PP_ALIGN.CENTER
    
    # ===== 第3页：为什么是现在（三列卡片） =====
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    bg = add_rounded_rect(slide, Inches(0), Inches(0), Inches(13.333), Inches(7.5), YOUJU_GREEN_BG)
    
    # 标题区域
    title_card = add_rounded_rect(slide, Inches(0.8), Inches(0.4), Inches(11.733), Inches(1.2), WHITE)
    add_title_shape(slide, "为什么是现在？", Inches(1), Inches(0.6), Inches(11.333), Inches(0.6), Pt(28), True, YOUJU_GREEN)
    add_body_text(slide, "房产中介行业正在经历三个不可逆的变化", Inches(1), Inches(1.1), Inches(11.333), Inches(0.4), Pt(14), TEXT_SECONDARY)
    
    # 三个趋势卡片
    trends = [
        ("🤖", "AI 能力成熟", "大模型从'玩具'变成'工具'，对话式交互门槛大幅降低"),
        ("📊", "数据已经在线", "ERP、房源、客户、交易系统沉淀了海量可用数据"),
        ("⚡", "效率竞争加剧", "客户响应速度、房源匹配精度决定成交转化率"),
    ]
    
    for i, (icon, title, desc) in enumerate(trends):
        left = Inches(0.8 + i * 4.2)
        top = Inches(2)
        
        # 卡片
        card = add_rounded_rect(slide, left, top, Inches(3.9), Inches(4), WHITE)
        
        # 图标背景
        icon_bg = add_circle(slide, left + Inches(1.55), top + Inches(0.5), Inches(0.8), Inches(0.8), YOUJU_GREEN_LIGHT)
        
        # 图标
        icon_box = slide.shapes.add_textbox(left + Inches(1.55), top + Inches(0.65), Inches(0.8), Inches(0.5))
        tf = icon_box.text_frame
        p = tf.paragraphs[0]
        p.text = icon
        p.font.size = Pt(32)
        p.alignment = PP_ALIGN.CENTER
        
        # 标题
        title_box = slide.shapes.add_textbox(left + Pt(12), top + Inches(1.5), Inches(3.9) - Pt(24), Inches(0.5))
        tf = title_box.text_frame
        p = tf.paragraphs[0]
        p.text = title
        p.font.size = Pt(18)
        p.font.bold = True
        p.font.color.rgb = YOUJU_GREEN
        p.font.name = "Microsoft YaHei"
        p.alignment = PP_ALIGN.CENTER
        
        # 描述
        desc_box = slide.shapes.add_textbox(left + Pt(12), top + Inches(2.1), Inches(3.9) - Pt(24), Inches(1.5))
        tf = desc_box.text_frame
        tf.word_wrap = True
        p = tf.paragraphs[0]
        p.text = desc
        p.font.size = Pt(12)
        p.font.color.rgb = TEXT_SECONDARY
        p.font.name = "Microsoft YaHei"
        p.line_spacing = 1.4
        p.alignment = PP_ALIGN.CENTER
    
    # 底部结论
    conclusion_card = add_rounded_rect(slide, Inches(0.8), Inches(6.2), Inches(11.733), Inches(0.9), YOUJU_GREEN)
    con_box = slide.shapes.add_textbox(Inches(1), Inches(6.4), Inches(11.333), Inches(0.5))
    tf = con_box.text_frame
    p = tf.paragraphs[0]
    p.text = "结论：现在不是'要不要用 AI'，而是'如何让 AI 真正嵌入业务流程'"
    p.font.size = Pt(14)
    p.font.bold = True
    p.font.color.rgb = WHITE
    p.font.name = "Microsoft YaHei"
    p.alignment = PP_ALIGN.CENTER
    
    # ===== 第4页：行业痛点（左右对比） =====
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    bg = add_rounded_rect(slide, Inches(0), Inches(0), Inches(13.333), Inches(7.5), WHITE)
    
    # 标题
    add_title_shape(slide, "房产中介的日常：为什么总被琐事困住？", Inches(0.8), Inches(0.4), Inches(11.733), Inches(0.8), Pt(28), True, YOUJU_GREEN)
    add_body_text(slide, "不是人不努力，而是工具没有跟上业务节奏", Inches(0.8), Inches(1.1), Inches(11.733), Inches(0.4), Pt(14), TEXT_SECONDARY)
    
    # 痛点卡片 - 2x2网格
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
        top = Inches(1.8 + row * 2.6)
        
        # 卡片
        card = add_rounded_rect(slide, left, top, Inches(5.8), Inches(2.3), WHITE, YOUJU_GREEN_LIGHT, Pt(1))
        
        # 图标
        icon_box = slide.shapes.add_textbox(left + Pt(12), top + Pt(12), Inches(0.6), Inches(0.5))
        tf = icon_box.text_frame
        p = tf.paragraphs[0]
        p.text = icon
        p.font.size = Pt(28)
        
        # 标题
        title_box = slide.shapes.add_textbox(left + Inches(0.8), top + Pt(12), Inches(3), Inches(0.4))
        tf = title_box.text_frame
        p = tf.paragraphs[0]
        p.text = title
        p.font.size = Pt(16)
        p.font.bold = True
        p.font.color.rgb = TEXT_PRIMARY
        p.font.name = "Microsoft YaHei"
        
        # 指标标签
        metric_bg = add_rounded_rect(slide, left + Inches(4), top + Pt(12), Inches(1.5), Inches(0.35), RgbColor(0xFF, 0xEB, 0xEE), RgbColor(0xEF, 0x44, 0x44), Pt(1))
        metric_box = slide.shapes.add_textbox(left + Inches(4), top + Pt(14), Inches(1.5), Inches(0.3))
        tf = metric_box.text_frame
        p = tf.paragraphs[0]
        p.text = metric
        p.font.size = Pt(11)
        p.font.bold = True
        p.font.color.rgb = RgbColor(0xEF, 0x44, 0x44)
        p.font.name = "Microsoft YaHei"
        p.alignment = PP_ALIGN.CENTER
        
        # 描述
        desc_box = slide.shapes.add_textbox(left + Pt(12), top + Inches(0.8), Inches(5.8) - Pt(24), Inches(1.2))
        tf = desc_box.text_frame
        tf.word_wrap = True
        p = tf.paragraphs[0]
        p.text = desc
        p.font.size = Pt(12)
        p.font.color.rgb = TEXT_SECONDARY
        p.font.name = "Microsoft YaHei"
        p.line_spacing = 1.3
    
    # ===== 第5页：UClaw是什么（中心辐射图） =====
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    bg = add_rounded_rect(slide, Inches(0), Inches(0), Inches(13.333), Inches(7.5), YOUJU_GREEN_BG)
    
    # 标题区域
    title_card = add_rounded_rect(slide, Inches(0.8), Inches(0.4), Inches(11.733), Inches(1.1), WHITE)
    add_title_shape(slide, "UClaw 是什么？", Inches(1), Inches(0.5), Inches(11.333), Inches(0.6), Pt(28), True, YOUJU_GREEN)
    add_body_text(slide, "一句话：与优居内部系统深度打通的业务 AI 超级入口", Inches(1), Inches(1), Inches(11.333), Inches(0.4), Pt(14), TEXT_SECONDARY)
    
    # 中心定义卡片
    center_card = add_rounded_rect(slide, Inches(2), Inches(2), Inches(9.333), Inches(1.8), WHITE, YOUJU_GREEN, Pt(2))
    
    center_text = slide.shapes.add_textbox(Inches(2.5), Inches(2.3), Inches(8.333), Inches(1.4))
    tf = center_text.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = "UClaw 是优居集团面向房产经纪业务打造的 AI 智能助手"
    p.font.size = Pt(16)
    p.font.bold = True
    p.font.color.rgb = YOUJU_GREEN
    p.font.name = "Microsoft YaHei"
    p.alignment = PP_ALIGN.CENTER
    
    # 三个特点
    features = [
        ("💬", "对话即办公", "自然语言交互，零学习成本"),
        ("🔗", "系统全打通", "ERP/房源/客户/交易一体化"),
        ("🔄", "业务闭环", "从查询到执行全流程覆盖"),
    ]
    
    for i, (icon, title, desc) in enumerate(features):
        left = Inches(0.8 + i * 4.2)
        top = Inches(4.2)
        
        # 卡片
        card = add_rounded_rect(slide, left, top, Inches(3.9), Inches(2.5), WHITE)
        
        # 图标背景
        icon_bg = add_circle(slide, left + Inches(1.55), top + Inches(0.3), Inches(0.6), Inches(0.6), YOUJU_GREEN_LIGHT)
        
        # 图标
        icon_box = slide.shapes.add_textbox(left + Inches(1.55), top + Inches(0.4), Inches(0.6), Inches(0.4))
        tf = icon_box.text_frame
        p = tf.paragraphs[0]
        p.text = icon
        p.font.size = Pt(24)
        p.alignment = PP_ALIGN.CENTER
        
        # 标题
        title_box = slide.shapes.add_textbox(left + Pt(12), top + Inches(1.1), Inches(3.9) - Pt(24), Inches(0.4))
        tf = title_box.text_frame
        p = tf.paragraphs[0]
        p.text = title
        p.font.size = Pt(16)
        p.font.bold = True
        p.font.color.rgb = YOUJU_GREEN
        p.font.name = "Microsoft YaHei"
        p.alignment = PP_ALIGN.CENTER
        
        # 描述
        desc_box = slide.shapes.add_textbox(left + Pt(12), top + Inches(1.5), Inches(3.9) - Pt(24), Inches(0.8))
        tf = desc_box.text_frame
        tf.word_wrap = True
        p = tf.paragraphs[0]
        p.text = desc
        p.font.size = Pt(11)
        p.font.color.rgb = TEXT_SECONDARY
        p.font.name = "Microsoft YaHei"
        p.alignment = PP_ALIGN.CENTER
    
    # ===== 第6-9页：四大场景（每个场景一页，带Demo） =====
    scenarios = [
        ("场景 ①", "智能房源匹配", "客户需求一句话，AI 秒级配盘 + 自动生成带看方案",
         "客户：想找青秀区三房，预算100万，近地铁\n\nUClaw：为您匹配到5套房源——\n1. XX花园 89㎡ 98万 地铁500米\n2. XX苑 95㎡ 102万 地铁800米\n...\n已生成带看路线，预计用时2小时",
         "⏱️ 时间节省：90%", "🎯 精准度：提升80%"),
        
        ("场景 ②", "客户跟进自动化", "从'人盯人'到'AI 自动提醒 + 推荐话术'",
         "UClaw：提醒！客户【张先生】看房后3天未跟进\n\n建议跟进话术：\n'张先生您好，上次看的XX花园那套还在，最近有2组客户也在关注，您考虑得怎么样了？'\n\n点击发送 → 自动记录跟进",
         "📈 跟进率：提升至95%", "😊 客户满意度：显著提升"),
        
        ("场景 ③", "经营数据秒查秒答", "从'3 天等报告'到'3 分钟出结果'",
         "店长：这个月各门店业绩怎么样？\n\nUClaw：本月业绩汇总——\n青秀店：38单（目标50单，76%）\n西乡塘店：28单（目标40单，70%）\n江南店：22单（目标35单，63%）\n建议：江南店需加强带看转化",
         "⚡ 查询速度：提升98%", "📊 决策效率：实时可控"),
        
        ("场景 ④", "联卖协作提效", "跨店房源客源精准匹配，分佣自动核算",
         "经纪人：我有客户想买青秀区三房，有没有其他店的房源？\n\nUClaw：匹配到3套跨店房源——\n• 西乡塘店：XX花园 95㎡ 105万\n• 江南店：XX苑 88㎡ 98万\n联卖分佣比例已自动计算，确认后推送给对方经纪人",
         "🤝 匹配率：提升至90%", "💰 分佣核算：自动准确"),
    ]
    
    for i, (tag, title, subtitle, demo, metric1, metric2) in enumerate(scenarios):
        slide = prs.slides.add_slide(prs.slide_layouts[6])
        bg = add_rounded_rect(slide, Inches(0), Inches(0), Inches(13.333), Inches(7.5), WHITE)
        
        # 顶部色条
        header = add_rounded_rect(slide, Inches(0), Inches(0), Inches(13.333), Inches(1.8), YOUJU_GREEN)
        
        # 场景标签
        tag_box = slide.shapes.add_textbox(Inches(0.8), Inches(0.3), Inches(2), Inches(0.4))
        tf = tag_box.text_frame
        p = tf.paragraphs[0]
        p.text = tag
        p.font.size = Pt(14)
        p.font.color.rgb = WHITE
        p.font.name = "Microsoft YaHei"
        
        # 标题
        title_box = slide.shapes.add_textbox(Inches(0.8), Inches(0.7), Inches(11.733), Inches(0.6))
        tf = title_box.text_frame
        p = tf.paragraphs[0]
        p.text = title
        p.font.size = Pt(32)
        p.font.bold = True
        p.font.color.rgb = WHITE
        p.font.name = "Microsoft YaHei"
        
        # 副标题
        sub_box = slide.shapes.add_textbox(Inches(0.8), Inches(1.3), Inches(11.733), Inches(0.4))
        tf = sub_box.text_frame
        p = tf.paragraphs[0]
        p.text = subtitle
        p.font.size = Pt(14)
        p.font.color.rgb = YOUJU_GREEN_LIGHT
        p.font.name = "Microsoft YaHei"
        
        # Demo卡片
        demo_card = add_rounded_rect(slide, Inches(0.8), Inches(2.2), Inches(11.733), Inches(3.8), YOUJU_GREEN_BG)
        
        demo_box = slide.shapes.add_textbox(Inches(1), Inches(2.4), Inches(11.333), Inches(3.4))
        tf = demo_box.text_frame
        tf.word_wrap = True
        p = tf.paragraphs[0]
        p.text = demo
        p.font.size = Pt(13)
        p.font.color.rgb = YOUJU_GREEN_DARK
        p.font.name = "Microsoft YaHei"
        p.line_spacing = 1.5
        
        # 指标卡片
        # 指标1
        m1_card = add_rounded_rect(slide, Inches(0.8), Inches(6.2), Inches(5.5), Inches(0.9), WHITE, YOUJU_GREEN, Pt(1))
        m1_box = slide.shapes.add_textbox(Inches(1), Inches(6.4), Inches(5.3), Inches(0.5))
        tf = m1_box.text_frame
        p = tf.paragraphs[0]
        p.text = metric1
        p.font.size = Pt(14)
        p.font.bold = True
        p.font.color.rgb = YOUJU_GREEN
        p.font.name = "Microsoft YaHei"
        p.alignment = PP_ALIGN.CENTER
        
        # 指标2
        m2_card = add_rounded_rect(slide, Inches(7), Inches(6.2), Inches(5.5), Inches(0.9), WHITE, ACCENT_ORANGE, Pt(1))
        m2_box = slide.shapes.add_textbox(Inches(7.2), Inches(6.4), Inches(5.3), Inches(0.5))
        tf = m2_box.text_frame
        p = tf.paragraphs[0]
        p.text = metric2
        p.font.size = Pt(14)
        p.font.bold = True
        p.font.color.rgb = ACCENT_ORANGE
        p.font.name = "Microsoft YaHei"
        p.alignment = PP_ALIGN.CENTER
    
    # ===== 第10页：效率对比（表格美化） =====
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    bg = add_rounded_rect(slide, Inches(0), Inches(0), Inches(13.333), Inches(7.5), YOUJU_GREEN_BG)
    
    # 标题
    title_card = add_rounded_rect(slide, Inches(0.8), Inches(0.4), Inches(11.733), Inches(1), WHITE)
    add_title_shape(slide, "效率对比：用 UClaw 前后发生了什么变化？", Inches(1), Inches(0.5), Inches(11.333), Inches(0.6), Pt(26), True, YOUJU_GREEN)
    
    # 表格背景
    table_bg = add_rounded_rect(slide, Inches(0.8), Inches(1.7), Inches(11.733), Inches(5), WHITE)
    
    # 表头
    headers = ["场景", "用 UClaw 前", "用 UClaw 后", "提效"]
    col_widths = [Inches(2.2), Inches(3.8), Inches(3.8), Inches(1.5)]
    
    # 表头背景
    header_bg = add_rounded_rect(slide, Inches(1), Inches(1.9), Inches(11.333), Inches(0.6), YOUJU_GREEN)
    
    x = Inches(1)
    for i, header in enumerate(headers):
        w = col_widths[i]
        hb = slide.shapes.add_textbox(x, Inches(2), w, Inches(0.4))
        tf = hb.text_frame
        p = tf.paragraphs[0]
        p.text = header
        p.font.size = Pt(13)
        p.font.bold = True
        p.font.color.rgb = WHITE
        p.font.name = "Microsoft YaHei"
        p.alignment = PP_ALIGN.CENTER
        x += w
    
    # 表格内容
    comparisons = [
        ("房源匹配", "30分钟手动筛选", "3秒AI匹配", "99%"),
        ("客户跟进", "遗漏率40%", "自动提醒0遗漏", "100%"),
        ("数据查询", "3天等报告", "3分钟出结果", "98%"),
        ("联卖协作", "匹配率50%", "精准匹配90%", "80%"),
        ("日报汇总", "2小时手工粘贴", "自动生成", "95%"),
    ]
    
    for row_idx, (scene, before, after, improve) in enumerate(comparisons):
        y = Inches(2.6 + row_idx * 0.65)
        x = Inches(1)
        
        # 行背景（斑马纹）
        if row_idx % 2 == 1:
            row_bg = add_rounded_rect(slide, x, y - Pt(2), Inches(11.333), Inches(0.6), YOUJU_GREEN_BG)
        
        for col_idx, cell_text in enumerate([scene, before, after, improve]):
            w = col_widths[col_idx]
            cell = slide.shapes.add_textbox(x + Pt(8), y, w - Pt(16), Inches(0.5))
            tf = cell.text_frame
            tf.word_wrap = True
            p = tf.paragraphs[0]
            p.text = cell_text
            p.font.size = Pt(11)
            p.font.color.rgb = TEXT_PRIMARY if col_idx < 3 else YOUJU_GREEN
            p.font.bold = (col_idx == 3)
            p.font.name = "Microsoft YaHei"
            p.alignment = PP_ALIGN.CENTER if col_idx > 0 else PP_ALIGN.LEFT
            x += w
    
    # ===== 第11页：真实案例（卡片式） =====
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    bg = add_rounded_rect(slide, Inches(0), Inches(0), Inches(13.333), Inches(7.5), WHITE)
    
    # 标题
    add_title_shape(slide, "真实案例：某城市门店如何用好 UClaw", Inches(0.8), Inches(0.4), Inches(11.733), Inches(0.8), Pt(26), True, YOUJU_GREEN)
    add_body_text(slide, "南宁试点门店，10 名经纪人，3 个月实践数据", Inches(0.8), Inches(1.1), Inches(11.733), Inches(0.4), Pt(14), TEXT_SECONDARY)
    
    # 案例卡片
    case_card = add_rounded_rect(slide, Inches(0.8), Inches(1.7), Inches(11.733), Inches(5), YOUJU_GREEN_BG)
    
    # 案例内容
    case_content = """📍 试点背景
• 门店：南宁青秀店
• 规模：10名经纪人
• 周期：3个月（2026年3-5月）

📊 关键成果
✓ 房源匹配时间：30分钟 → 3分钟（效率提升90%）
✓ 客户跟进遗漏率：40% → 5%（降低87%）
✓ 数据报表产出时间：3天 → 3分钟（效率提升98%）
✓ 经纪人满意度：92%（认为UClaw显著提升了工作效率）

💬 典型反馈
"以前找房源要翻好几个系统，现在一句话就搞定，省下来的时间可以多带看2组客户。" 
—— 经纪人小李"""
    
    case_box = slide.shapes.add_textbox(Inches(1), Inches(1.9), Inches(11.333), Inches(4.6))
    tf = case_box.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = case_content
    p.font.size = Pt(13)
    p.font.color.rgb = YOUJU_GREEN_DARK
    p.font.name = "Microsoft YaHei"
    p.line_spacing = 1.5
    
    # ===== 第12页：落地四步法（时间轴） =====
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    bg = add_rounded_rect(slide, Inches(0), Inches(0), Inches(13.333), Inches(7.5), YOUJU_GREEN_BG)
    
    # 标题
    title_card = add_rounded_rect(slide, Inches(0.8), Inches(0.4), Inches(11.733), Inches(1), WHITE)
    add_title_shape(slide, "如何开始：UClaw 落地四步法", Inches(1), Inches(0.5), Inches(11.333), Inches(0.6), Pt(26), True, YOUJU_GREEN)
    
    # 时间轴
    steps = [
        ("01", "系统接入", "1周", "完成UClaw与ERP、房源、客户系统的数据对接"),
        ("02", "试点验证", "2周", "选择1-2家门店试点，收集反馈，优化场景"),
        ("03", "培训推广", "1周", "制作操作手册，开展全员培训"),
        ("04", "规模化应用", "持续", "全公司推广，持续迭代优化"),
    ]
    
    # 时间轴线
    timeline = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.8), Inches(3.5), Inches(11.733), Pt(4))
    timeline.fill.solid()
    timeline.fill.fore_color.rgb = YOUJU_GREEN_LIGHT
    timeline.line.fill.background()
    
    for i, (num, title, time, desc) in enumerate(steps):
        left = Inches(1 + i * 3)
        
        # 节点圆圈
        circle = add_circle(slide, left + Inches(1.1), Inches(3.35), Inches(0.5), Inches(0.5), YOUJU_GREEN)
        
        # 编号
        num_box = slide.shapes.add_textbox(left + Inches(1.1), Inches(3.45), Inches(0.5), Inches(0.3))
        tf = num_box.text_frame
        p = tf.paragraphs[0]
        p.text = num
        p.font.size = Pt(16)
        p.font.bold = True
        p.font.color.rgb = WHITE
        p.font.name = "Microsoft YaHei"
        p.alignment = PP_ALIGN.CENTER
        
        # 卡片
        step_card = add_rounded_rect(slide, left, Inches(4.2), Inches(2.8), Inches(2.5), WHITE)
        
        # 标题
        title_box = slide.shapes.add_textbox(left + Pt(12), Inches(4.4), Inches(2.8) - Pt(24), Inches(0.4))
        tf = title_box.text_frame
        p = tf.paragraphs[0]
        p.text = title
        p.font.size = Pt(16)
        p.font.bold = True
        p.font.color.rgb = YOUJU_GREEN
        p.font.name = "Microsoft YaHei"
        
        # 时间标签
        time_bg = add_rounded_rect(slide, left + Inches(0.8), Inches(4.9), Inches(1.2), Inches(0.3), YOUJU_GREEN_LIGHT)
        time_box = slide.shapes.add_textbox(left + Inches(0.8), Inches(4.92), Inches(1.2), Inches(0.26))
        tf = time_box.text_frame
        p = tf.paragraphs[0]
        p.text = time
        p.font.size = Pt(11)
        p.font.color.rgb = YOUJU_GREEN
        p.font.name = "Microsoft YaHei"
        p.alignment = PP_ALIGN.CENTER
        
        # 描述
        desc_box = slide.shapes.add_textbox(left + Pt(12), Inches(5.3), Inches(2.8) - Pt(24), Inches(1.2))
        tf = desc_box.text_frame
        tf.word_wrap = True
        p = tf.paragraphs[0]
        p.text = desc
        p.font.size = Pt(11)
        p.font.color.rgb = TEXT_SECONDARY
        p.font.name = "Microsoft YaHei"
        p.line_spacing = 1.3
    
    # ===== 第13页：AI边界（三栏对比） =====
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    bg = add_rounded_rect(slide, Inches(0), Inches(0), Inches(13.333), Inches(7.5), WHITE)
    
    # 标题
    add_title_shape(slide, "AI 不是万能的：UClaw 的边界与正确用法", Inches(0.8), Inches(0.4), Inches(11.733), Inches(0.8), Pt(26), True, YOUJU_GREEN)
    add_body_text(slide, "明确 AI 能做什么、不能做什么，避免过度期待", Inches(0.8), Inches(1.1), Inches(11.733), Inches(0.4), Pt(14), TEXT_SECONDARY)
    
    # 三栏
    boundaries = [
        ("✅", "AI 擅长的", [
            "数据查询与汇总",
            "标准化文案生成",
            "定时提醒与推送",
            "信息匹配与推荐",
        ], YOUJU_GREEN),
        ("❌", "AI 不擅长的", [
            "复杂谈判策略",
            "人情世故判断",
            "最终决策责任",
            "情感深度沟通",
        ], RgbColor(0xEF, 0x44, 0x44)),
        ("⚠️", "需人机协作的", [
            "重要客户谈判",
            "复杂纠纷处理",
            "个性化服务设计",
        ], ACCENT_ORANGE),
    ]
    
    for i, (icon, title, items, color) in enumerate(boundaries):
        left = Inches(0.8 + i * 4.2)
        top = Inches(1.8)
        
        # 卡片
        card = add_rounded_rect(slide, left, top, Inches(3.9), Inches(4.8), WHITE, color, Pt(2))
        
        # 顶部色条
        color_bar = add_rounded_rect(slide, left, top, Inches(3.9), Inches(0.5), color)
        
        # 标题
        title_box = slide.shapes.add_textbox(left + Pt(12), top + Pt(8), Inches(3.9) - Pt(24), Inches(0.4))
        tf = title_box.text_frame
        p = tf.paragraphs[0]
        p.text = f"{icon} {title}"
        p.font.size = Pt(16)
        p.font.bold = True
        p.font.color.rgb = WHITE
        p.font.name = "Microsoft YaHei"
        
        # 列表项
        y = top + Inches(0.8)
        for item in items:
            item_box = slide.shapes.add_textbox(left + Pt(16), y, Inches(3.9) - Pt(32), Inches(0.8))
            tf = item_box.text_frame
            tf.word_wrap = True
            p = tf.paragraphs[0]
            p.text = f"• {item}"
            p.font.size = Pt(12)
            p.font.color.rgb = TEXT_SECONDARY
            p.font.name = "Microsoft YaHei"
            y += Inches(0.7)
    
    # ===== 第14页：总结 =====
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    bg = add_rounded_rect(slide, Inches(0), Inches(0), Inches(13.333), Inches(7.5), YOUJU_GREEN)
    
    # 大标题
    title = slide.shapes.add_textbox(Inches(1), Inches(2.5), Inches(11.333), Inches(1.5))
    tf = title.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = "UClaw 不是让经纪人变少，\n而是让每位经纪人把时间花在更重要的事情上。"
    p.font.size = Pt(36)
    p.font.bold = True
    p.font.color.rgb = WHITE
    p.font.name = "Microsoft YaHei"
    p.alignment = PP_ALIGN.CENTER
    
    # 关键词
    keywords = slide.shapes.add_textbox(Inches(1), Inches(4.5), Inches(11.333), Inches(0.8))
    tf = keywords.text_frame
    p = tf.paragraphs[0]
    p.text = "找房更快 · 跟进更准 · 数据更清 · 协作更顺"
    p.font.size = Pt(22)
    p.font.color.rgb = YOUJU_GREEN_LIGHT
    p.font.name = "Microsoft YaHei"
    p.alignment = PP_ALIGN.CENTER
    
    # 底部信息
    footer = slide.shapes.add_textbox(Inches(1), Inches(6), Inches(11.333), Inches(1))
    tf = footer.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = "主讲：冉启荣  |  优居集团业务策略中心总经理\nUClaw（优居虾）· 让 AI 真正嵌入业务流程"
    p.font.size = Pt(14)
    p.font.color.rgb = WHITE
    p.font.name = "Microsoft YaHei"
    p.alignment = PP_ALIGN.CENTER
    p.line_spacing = 1.5
    
    # 保存
    output_path = "/root/.openclaw/workspace/presentation/UClaw_AI培训_视觉美化版.pptx"
    prs.save(output_path)
    print(f"PPT已生成: {output_path}")
    print(f"总页数: {len(prs.slides)}")
    
    return output_path

if __name__ == "__main__":
    create_ppt()
