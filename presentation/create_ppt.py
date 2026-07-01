#!/usr/bin/env python3
"""
优居虾培训课件PPT生成器
品牌视觉规范：
- 主色：优居绿 #00A651
- 辅色：深绿 #008C44, 浅绿 #E6F7ED
- 背景：纯白到浅绿渐变
- 文字：深灰 #333333
- 风格：扁平化、圆角、适度阴影、信息层级清晰
"""

from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE
from pptx.oxml.ns import nsmap
from pptx.oxml import parse_xml
from lxml import etree
import os

# Alias for compatibility
RgbColor = RGBColor

# 优居品牌色
YOUJU_GREEN = RgbColor(0x00, 0xA6, 0x51)      # #00A651
DARK_GREEN = RgbColor(0x00, 0x8C, 0x44)       # #008C44
LIGHT_GREEN = RgbColor(0xE6, 0xF7, 0xED)      # #E6F7ED
TEXT_DARK = RgbColor(0x33, 0x33, 0x33)        # #333333
TEXT_GRAY = RgbColor(0x66, 0x66, 0x66)        # #666666
TEXT_LIGHT = RgbColor(0x99, 0x99, 0x99)       # #999999
WHITE = RgbColor(0xFF, 0xFF, 0xFF)
BG_GRADIENT_START = RgbColor(0xFF, 0xFF, 0xFF)  # 纯白
BG_GRADIENT_END = RgbColor(0xF5, 0xFA, 0xF7)    # 接近浅绿

def set_slide_bg_gradient(slide):
    """设置幻灯片背景为白到浅绿渐变"""
    background = slide.background
    fill = background.fill
    fill.gradient()
    fill.gradient_angle = 270  # 从上到下
    fill.gradient_stops[0].color.rgb = BG_GRADIENT_START
    fill.gradient_stops[1].color.rgb = BG_GRADIENT_END

def add_title_shape(slide, text, left, top, width, height, font_size=Pt(44)):
    """添加标题文本框"""
    shape = slide.shapes.add_textbox(left, top, width, height)
    tf = shape.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = text
    p.font.size = font_size
    p.font.bold = True
    p.font.color.rgb = TEXT_DARK
    p.font.name = "Microsoft YaHei"
    return shape

def add_subtitle_shape(slide, text, left, top, width, height, font_size=Pt(18)):
    """添加副标题文本框"""
    shape = slide.shapes.add_textbox(left, top, width, height)
    tf = shape.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = text
    p.font.size = font_size
    p.font.color.rgb = TEXT_GRAY
    p.font.name = "Microsoft YaHei"
    return shape

def add_body_text(slide, text, left, top, width, height, font_size=Pt(14)):
    """添加正文文本框"""
    shape = slide.shapes.add_textbox(left, top, width, height)
    tf = shape.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = text
    p.font.size = font_size
    p.font.color.rgb = TEXT_DARK
    p.font.name = "Microsoft YaHei"
    return shape

def add_rounded_rect(slide, left, top, width, height, fill_color, line_color=None):
    """添加圆角矩形"""
    shape = slide.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE,
        left, top, width, height
    )
    shape.fill.solid()
    shape.fill.fore_color.rgb = fill_color
    if line_color:
        shape.line.color.rgb = line_color
        shape.line.width = Pt(1)
    else:
        shape.line.fill.background()
    # 设置圆角
    spPr = shape._element.spPr
    return shape

def add_card(slide, left, top, width, height, title, content, icon=""):
    """添加卡片元素（带阴影效果）"""
    # 阴影层（浅灰色）
    shadow = add_rounded_rect(slide, left + Pt(2), top + Pt(2), width, height,
                              RgbColor(0xDD, 0xDD, 0xDD))
    shadow.fill.fore_color.rgb = RgbColor(0xE0, 0xE0, 0xE0)
    
    # 主卡片（白色背景）
    card = add_rounded_rect(slide, left, top, width, height, WHITE)
    
    # 标题
    if title:
        title_box = slide.shapes.add_textbox(left + Pt(12), top + Pt(10), 
                                              width - Pt(24), Pt(30))
        tf = title_box.text_frame
        p = tf.paragraphs[0]
        p.text = icon + " " + title if icon else title
        p.font.size = Pt(16)
        p.font.bold = True
        p.font.color.rgb = YOUJU_GREEN
        p.font.name = "Microsoft YaHei"
    
    # 内容
    if content:
        content_box = slide.shapes.add_textbox(left + Pt(12), 
                                                top + Pt(40) if title else top + Pt(12),
                                                width - Pt(24), 
                                                height - Pt(60) if title else height - Pt(24))
        tf = content_box.text_frame
        tf.word_wrap = True
        p = tf.paragraphs[0]
        p.text = content
        p.font.size = Pt(12)
        p.font.color.rgb = TEXT_GRAY
        p.font.name = "Microsoft YaHei"
    
    return card

def add_section_tag(slide, text, left, top):
    """添加章节标签（绿色圆角标签）"""
    tag_width = Inches(2.5)
    tag_height = Pt(24)
    
    shape = add_rounded_rect(slide, left, top, tag_width, tag_height, 
                              LIGHT_GREEN, YOUJU_GREEN)
    
    text_box = slide.shapes.add_textbox(left, top, tag_width, tag_height)
    tf = text_box.text_frame
    tf.word_wrap = False
    p = tf.paragraphs[0]
    p.text = text
    p.font.size = Pt(11)
    p.font.bold = True
    p.font.color.rgb = DARK_GREEN
    p.font.name = "Microsoft YaHei"
    p.alignment = PP_ALIGN.CENTER

def create_presentation():
    """创建28页培训课件PPT"""
    prs = Presentation()
    prs.slide_width = Inches(13.333)  # 16:9
    prs.slide_height = Inches(7.5)
    
    # ===== 第1页：封面 =====
    slide = prs.slides.add_slide(prs.slide_layouts[6])  # 空白布局
    set_slide_bg_gradient(slide)
    
    # 优居虾图标
    icon_box = slide.shapes.add_textbox(Inches(5.5), Inches(1.5), Inches(2), Inches(1))
    tf = icon_box.text_frame
    p = tf.paragraphs[0]
    p.text = "🦐"
    p.font.size = Pt(72)
    p.alignment = PP_ALIGN.CENTER
    
    # 主标题
    title = slide.shapes.add_textbox(Inches(1), Inches(2.8), Inches(11.333), Inches(1.2))
    tf = title.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = "AI时代，房产中介的效率革命"
    p.font.size = Pt(48)
    p.font.bold = True
    p.font.color.rgb = YOUJU_GREEN
    p.font.name = "Microsoft YaHei"
    p.alignment = PP_ALIGN.CENTER
    
    # 副标题
    subtitle = slide.shapes.add_textbox(Inches(1), Inches(4.2), Inches(11.333), Inches(0.6))
    tf = subtitle.text_frame
    p = tf.paragraphs[0]
    p.text = "当一个AI住进了公司"
    p.font.size = Pt(24)
    p.font.color.rgb = TEXT_GRAY
    p.font.name = "Microsoft YaHei"
    p.alignment = PP_ALIGN.CENTER
    
    # 主讲人信息
    speaker = slide.shapes.add_textbox(Inches(1), Inches(5.2), Inches(11.333), Inches(0.5))
    tf = speaker.text_frame
    p = tf.paragraphs[0]
    p.text = "主讲 · 天问（冉启荣）"
    p.font.size = Pt(16)
    p.font.color.rgb = YOUJU_GREEN
    p.font.name = "Microsoft YaHei"
    p.alignment = PP_ALIGN.CENTER
    
    # 底部信息
    footer = slide.shapes.add_textbox(Inches(1), Inches(6.2), Inches(11.333), Inches(0.8))
    tf = footer.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = "优居虾（UClaw）· 空白游学 · 第一天下午\n2026年6月29日 · 14:31-15:30"
    p.font.size = Pt(14)
    p.font.color.rgb = TEXT_LIGHT
    p.font.name = "Microsoft YaHei"
    p.alignment = PP_ALIGN.CENTER
    
    # ===== 第2页：目录 =====
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_slide_bg_gradient(slide)
    
    add_title_shape(slide, "目 录", Inches(0.8), Inches(0.5), Inches(11.733), Inches(0.8), Pt(36))
    
    # 9个目录项，3列3行
    toc_items = [
        ("01", "认识优居虾", "我是谁 / 从哪来 / 能做什么"),
        ("02", "AI的两条战线", "承接上午君兰的内容"),
        ("03", "中介的一天", "时间都去哪了"),
        ("04", "5大痛点", "让听众点头"),
        ("05", "6大核心能力", "全景图 + 逐个拆解"),
        ("06", "店长实战", "4个管理场景"),
        ("07", "经纪人实战", "4个一线场景"),
        ("08", "对比与案例", "用数字说话"),
        ("09", "诚实清单", "能做的 / 不能做的 / 规划中"),
    ]
    
    for i, (num, title, desc) in enumerate(toc_items):
        row = i // 3
        col = i % 3
        left = Inches(0.8 + col * 4.2)
        top = Inches(1.5 + row * 1.8)
        
        # 编号
        num_box = slide.shapes.add_textbox(left, top, Inches(0.8), Inches(0.6))
        tf = num_box.text_frame
        p = tf.paragraphs[0]
        p.text = num
        p.font.size = Pt(32)
        p.font.bold = True
        p.font.color.rgb = YOUJU_GREEN
        p.font.name = "Microsoft YaHei"
        
        # 标题
        title_box = slide.shapes.add_textbox(left + Inches(0.9), top, Inches(3), Inches(0.5))
        tf = title_box.text_frame
        p = tf.paragraphs[0]
        p.text = title
        p.font.size = Pt(18)
        p.font.bold = True
        p.font.color.rgb = TEXT_DARK
        p.font.name = "Microsoft YaHei"
        
        # 描述
        desc_box = slide.shapes.add_textbox(left + Inches(0.9), top + Inches(0.5), Inches(3), Inches(0.6))
        tf = desc_box.text_frame
        p = tf.paragraphs[0]
        p.text = desc
        p.font.size = Pt(12)
        p.font.color.rgb = TEXT_GRAY
        p.font.name = "Microsoft YaHei"
    
    # ===== 第3-28页：简化处理，添加关键内容 =====
    
    # 第3页：我是谁
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_slide_bg_gradient(slide)
    add_section_tag(slide, "第一章 · 认识优居虾", Inches(0.8), Inches(0.5))
    add_title_shape(slide, "我是谁？", Inches(0.8), Inches(1), Inches(11.733), Inches(0.8), Pt(36))
    
    # 左右对比卡片
    add_card(slide, Inches(0.8), Inches(2.2), Inches(5.5), Inches(3.5), 
             "我不是……", "不是一个APP\n不是一个独立系统\n不需要下载安装\n不需要单独登录\n不需要专门学习", "❌")
    add_card(slide, Inches(7), Inches(2.2), Inches(5.5), Inches(3.5), 
             "我是……", "住在企业微信里的数字同事\n名字叫优居虾（UClaw）\n打开企微就能对话\n7×24在线，随叫随到\n会打字就会用，零门槛", "✅")
    
    # 底部提示
    tip = slide.shapes.add_textbox(Inches(0.8), Inches(6.2), Inches(11.733), Inches(1))
    tf = tip.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = "💬 一句话自我介绍：你每天早上到公司，打开企业微信，有一个同事已经在线了——不用打卡、不会请假、随时能回答问题、还能帮你查数据写文案。"
    p.font.size = Pt(13)
    p.font.color.rgb = DARK_GREEN
    p.font.name = "Microsoft YaHei"
    
    # 第4页：我来自哪里
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_slide_bg_gradient(slide)
    add_section_tag(slide, "第一章 · 认识优居虾", Inches(0.8), Inches(0.5))
    add_title_shape(slide, "我来自哪里？", Inches(0.8), Inches(1), Inches(11.733), Inches(0.8), Pt(36))
    add_subtitle_shape(slide, "不是实验室产品，是在优居日常工作中长出来的", 
                       Inches(0.8), Inches(1.7), Inches(11.733), Inches(0.4), Pt(14))
    
    # 时间线
    timeline_items = [
        ("v0.1", "起步 · 简单对话", "刚出生的时候只会聊天，能回答基础问题，像个实习生"),
        ("v0.5", "能力觉醒 · 数据与自动化", "开始能查数据、做分析、对接业务系统——从「能聊」变成「能做」"),
        ("v1.0", "全面进化 · 覆盖多场景", "数据查询、智能表格管理、文案生成、知识检索、自动化任务、文档处理"),
    ]
    
    for i, (ver, title, desc) in enumerate(timeline_items):
        top = Inches(2.5 + i * 1.5)
        # 版本号
        ver_box = slide.shapes.add_textbox(Inches(0.8), top, Inches(1.2), Inches(0.5))
        tf = ver_box.text_frame
        p = tf.paragraphs[0]
        p.text = ver
        p.font.size = Pt(18)
        p.font.bold = True
        p.font.color.rgb = YOUJU_GREEN
        p.font.name = "Microsoft YaHei"
        
        # 标题
        title_box = slide.shapes.add_textbox(Inches(2.2), top, Inches(4), Inches(0.4))
        tf = title_box.text_frame
        p = tf.paragraphs[0]
        p.text = title
        p.font.size = Pt(16)
        p.font.bold = True
        p.font.color.rgb = TEXT_DARK
        p.font.name = "Microsoft YaHei"
        
        # 描述
        desc_box = slide.shapes.add_textbox(Inches(2.2), top + Inches(0.4), Inches(9), Inches(0.8))
        tf = desc_box.text_frame
        tf.word_wrap = True
        p = tf.paragraphs[0]
        p.text = desc
        p.font.size = Pt(12)
        p.font.color.rgb = TEXT_GRAY
        p.font.name = "Microsoft YaHei"
        
        # 连接线
        if i < len(timeline_items) - 1:
            line = slide.shapes.add_connector(1, Inches(1.4), top + Inches(0.6), Inches(1.4), top + Inches(1.4))
            line.line.color.rgb = YOUJU_GREEN
            line.line.width = Pt(2)
    
    # 第5页：AI的两条战线
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_slide_bg_gradient(slide)
    add_section_tag(slide, "第一章 · 承上启下", Inches(0.8), Inches(0.5))
    add_title_shape(slide, "AI的两条战线", Inches(0.8), Inches(1), Inches(11.733), Inches(0.8), Pt(36))
    add_subtitle_shape(slide, "上午君兰讲了交易客服端的AI自动化 → 那么经纪人端呢？",
                       Inches(0.8), Inches(1.7), Inches(11.733), Inches(0.4), Pt(14))
    
    # 左右对比
    add_card(slide, Inches(0.8), Inches(2.5), Inches(5.5), Inches(3.5),
             "上午 · 交易客服端", "主讲：君兰\n\n• 材料核验自动化\n• 交易流程智能提醒\n• 风险预警与合规审查\n• 合同智能审查辅助", "🔵")
    
    add_card(slide, Inches(7), Inches(2.5), Inches(5.5), Inches(3.5),
             "下午 · 经纪人端", "主讲：天问（冉启荣）\n\n• 数据随时查询\n• 智能表格管理\n• 文案自动生成\n• 知识随时检索\n• 自动化任务执行\n• 文档处理与发布", "🟢")
    
    # 底部总结
    summary = slide.shapes.add_textbox(Inches(0.8), Inches(6.3), Inches(11.733), Inches(0.6))
    tf = summary.text_frame
    p = tf.paragraphs[0]
    p.text = "合起来 = 房产交易全链路的 AI 覆盖 · 从客服到经纪人，从前台到后台"
    p.font.size = Pt(14)
    p.font.bold = True
    p.font.color.rgb = YOUJU_GREEN
    p.font.name = "Microsoft YaHei"
    p.alignment = PP_ALIGN.CENTER
    
    # 第6页：中介的一天
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_slide_bg_gradient(slide)
    add_section_tag(slide, "第二章 · 痛点共鸣", Inches(0.8), Inches(0.5))
    add_title_shape(slide, "房产中介的一天：时间都去哪了？", Inches(0.8), Inches(1), Inches(11.733), Inches(0.8), Pt(32))
    
    # 统计数据
    stats = [
        ("12h+", "平均工作时长"),
        ("40%", "花在琐事上"),
        ("60%", "真正产出时间"),
    ]
    for i, (num, label) in enumerate(stats):
        left = Inches(1.5 + i * 4)
        # 数字
        num_box = slide.shapes.add_textbox(left, Inches(2), Inches(3), Inches(0.8))
        tf = num_box.text_frame
        p = tf.paragraphs[0]
        p.text = num
        p.font.size = Pt(48)
        p.font.bold = True
        p.font.color.rgb = YOUJU_GREEN if i == 2 else (TEXT_GRAY if i == 1 else RgbColor(0xFF, 0x44, 0x44))
        p.font.name = "Microsoft YaHei"
        p.alignment = PP_ALIGN.CENTER
        
        # 标签
        label_box = slide.shapes.add_textbox(left, Inches(2.8), Inches(3), Inches(0.4))
        tf = label_box.text_frame
        p = tf.paragraphs[0]
        p.text = label
        p.font.size = Pt(12)
        p.font.color.rgb = TEXT_GRAY
        p.font.name = "Microsoft YaHei"
        p.alignment = PP_ALIGN.CENTER
    
    # 6个痛点卡片
    pain_points = [
        ("找房源", "系统里翻来翻去，客户需求说了一大堆，系统搜不出来"),
        ("打电话/回访", "客户看完房要跟进、老客户要维护、新线索要触达，全靠脑子记"),
        ("查数据", "问财务要业绩、问运营要数据、问IT要报表，跑断腿等半天"),
        ("写文案", "房源描述要写、朋友圈要发、日报要交，憋半天写不出像样的"),
        ("填表格", "各种系统要录入、各种表格要填写、各种报告要汇总"),
        ("学制度", "公司制度、交易流程、政策法规，新人培训周期长"),
    ]
    
    for i, (title, desc) in enumerate(pain_points):
        row = i // 3
        col = i % 3
        left = Inches(0.8 + col * 4.2)
        top = Inches(3.5 + row * 1.8)
        add_card(slide, left, top, Inches(3.9), Inches(1.5), title, desc)
    
    # 第7页：5大痛点（带解决状态）
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_slide_bg_gradient(slide)
    add_section_tag(slide, "第二章 · 痛点共鸣", Inches(0.8), Inches(0.5))
    add_title_shape(slide, "中小中介的5个真实痛点", Inches(0.8), Inches(1), Inches(11.733), Inches(0.8), Pt(32))
    add_subtitle_shape(slide, "看看这些场景，是不是每天都在发生？（标注了解决进度）",
                       Inches(0.8), Inches(1.7), Inches(11.733), Inches(0.4), Pt(12))
    
    pains = [
        ("01", "找房源像大海捞针", "客户需求复杂，系统搜不出来", "规划中", YOUJU_GREEN),
        ("02", "客户跟进靠脑子记", "漏了跟进、忘了回访", "规划中", YOUJU_GREEN),
        ("03", "数据查询跑断腿", "问财务、问运营、问IT", "已解决", RgbColor(0x22, 0xC5, 0x5E)),
        ("04", "新人上手慢", "培训周期长，老带新成本高", "已解决", RgbColor(0x22, 0xC5, 0x5E)),
        ("05", "忙一天，没成交", "时间都花在琐事上", "部分解决", RgbColor(0xF5, 0x9E, 0x0B)),
    ]
    
    for i, (num, title, desc, status, color) in enumerate(pains):
        left = Inches(0.8 + i * 2.5)
        # 卡片背景
        card = add_rounded_rect(slide, left, Inches(2.5), Inches(2.3), Inches(3.5), WHITE)
        
        # 编号
        num_box = slide.shapes.add_textbox(left + Inches(1.8), Inches(2.6), Inches(0.4), Inches(0.5))
        tf = num_box.text_frame
        p = tf.paragraphs[0]
        p.text = num
        p.font.size = Pt(36)
        p.font.bold = True
        p.font.color.rgb = RgbColor(0xFF, 0x44, 0x44)
        p.font.name = "Microsoft YaHei"
        p.alignment = PP_ALIGN.RIGHT
        
        # 标题
        title_box = slide.shapes.add_textbox(left + Inches(0.15), Inches(3.2), Inches(2), Inches(0.8))
        tf = title_box.text_frame
        tf.word_wrap = True
        p = tf.paragraphs[0]
        p.text = title
        p.font.size = Pt(14)
        p.font.bold = True
        p.font.color.rgb = TEXT_DARK
        p.font.name = "Microsoft YaHei"
        
        # 描述
        desc_box = slide.shapes.add_textbox(left + Inches(0.15), Inches(4), Inches(2), Inches(0.8))
        tf = desc_box.text_frame
        tf.word_wrap = True
        p = tf.paragraphs[0]
        p.text = desc
        p.font.size = Pt(11)
        p.font.color.rgb = TEXT_GRAY
        p.font.name = "Microsoft YaHei"
        
        # 状态标签
        status_box = slide.shapes.add_textbox(left + Inches(0.15), Inches(4.8), Inches(2), Inches(0.4))
        tf = status_box.text_frame
        p = tf.paragraphs[0]
        p.text = status
        p.font.size = Pt(10)
        p.font.color.rgb = color
        p.font.name = "Microsoft YaHei"
    
    # 底部提示
    tip = slide.shapes.add_textbox(Inches(0.8), Inches(6.3), Inches(11.733), Inches(0.6))
    tf = tip.text_frame
    p = tf.paragraphs[0]
    p.text = "实事求是：房源匹配和客户跟进目前还在规划中，但数据查询、知识检索、文案生成、表格管理这些已经能帮你省大量时间。"
    p.font.size = Pt(12)
    p.font.color.rgb = DARK_GREEN
    p.font.name = "Microsoft YaHei"
    
    # 第8页：6大核心能力
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_slide_bg_gradient(slide)
    add_section_tag(slide, "第三章 · 核心能力", Inches(0.8), Inches(0.5))
    add_title_shape(slide, "优居虾 6大核心能力", Inches(0.8), Inches(1), Inches(11.733), Inches(0.8), Pt(32))
    add_subtitle_shape(slide, "每个能力 = 一句话 + 一个真实场景",
                       Inches(0.8), Inches(1.7), Inches(11.733), Inches(0.4), Pt(12))
    
    capabilities = [
        ("📊", "数据查询", "问一句，出报表", "本月南宁租赁签单量多少？→ 直接出数据"),
        ("📋", "智能表格管理", "建表、读写、管理，一句话搞定", "帮我建一个客户跟进表 → 自动创建"),
        ("✍️", "文案生成", "房源描述、朋友圈、日报一键生成", "写一段XX小区房源文案 → 10秒出3版"),
        ("🔍", "知识检索", "公司制度、交易流程随时问", "二手房过户需要什么材料？→ 秒回"),
        ("⚡", "自动化任务", "定时推送、日报自动生成", "每天早上自动推送昨日业绩"),
        ("📄", "文档处理", "读取、编辑、发布企业微信文档", "读取XX文档并帮我改写 → 自动完成"),
    ]
    
    for i, (icon, title, desc, scene) in enumerate(capabilities):
        row = i // 3
        col = i % 3
        left = Inches(0.8 + col * 4.2)
        top = Inches(2.3 + row * 2.5)
        
        # 卡片
        add_card(slide, left, top, Inches(3.9), Inches(2.2), title, desc + "\n\n💡 " + scene, icon)
    
    # 第9-14页：能力详解（每个能力一页）
    capabilities_detail = [
        ("📊", "数据查询：问一句，出报表", 
         "以前：打开系统 → 选城市 → 选部门 → 选时间 → 导出数据 → 手动汇总 → 30分钟~2小时\n\n现在：打开企微 → 找优居虾 → 「帮我查一下本月南宁的签单量」 → 10~30秒",
         "你：本月南宁战区签单量是多少？\n优居虾：2026年6月南宁战区签单数据——\n二手房：XX单 | 租赁：XX单 | 新房：XX单 | 合计：XX单"),
        
        ("📋", "智能表格管理：建表、读写、管理",
         "创建表格：「帮我建一个客户跟进表，包含姓名、电话、需求区域、预算、状态」 → 自动创建\n\n读写数据：「帮我查一下上周新增的客户有哪些」 → 自动读取并汇总\n\n成员管理：「给这个表格添加王冬梅为管理员」 → 自动添加",
         "你：帮我创建一个智能表格，叫「XX门店客户跟进表」，字段包括：客户姓名、联系电话、需求区域、预算范围、跟进状态、备注\n优居虾：✅ 已创建成功！表格名称：XX门店客户跟进表 | 子表：客户列表 | 字段：6个"),
        
        ("✍️", "文案生成：不憋半天，10秒出3版",
         "房源推广文案：输入房源信息 → 自动生成3版朋友圈文案\n\n日报/周报：「帮我写一份今日工作日报」 → 自动汇总生成\n\n朋友圈文案：每天不再词穷，AI帮你写",
         "你：帮我写一套青秀区XX小区120㎡三居室的房源推广文案，要发朋友圈和58同城\n优居虾：生成3版——\n📱 朋友圈版：短文案，emoji丰富\n🌐 58同城版：详细参数，专业描述\n💬 私聊版：一对一沟通话术"),
        
        ("🔍", "知识检索：随时问，秒回答",
         "业务场景：「二手房过户需要什么材料？」 → 秒回完整清单\n\n公司内部：「我们公司的考勤制度是怎样的？」 → 秒回制度要点\n\n特别对新人友好：不用等老员工有空教你，有问题随时问",
         "你：二手房过户需要什么材料？\n优居虾：二手房过户所需材料清单：\n1. 买卖双方身份证原件\n2. 不动产权证\n3. 契税完税证明\n4. 买卖合同\n5. ...（完整清单）"),
        
        ("⚡", "自动化任务：设置一次，自动执行",
         "定时推送：每天早上9点自动推送昨日业绩\n\n定时提醒：设置重要事项自动提醒\n\n定时报告：每周/每月自动生成数据报告",
         "你：帮我设置每天早上9点推送昨日业绩\n优居虾：✅ 已设置！每天早上9:00自动推送昨日业绩数据。你也可以随时手动查询：「今天的数据怎么样？」"),
        
        ("📄", "文档处理：读取、编辑、发布",
         "读取文档：「读取XX文档内容」 → 自动获取全文\n\n编辑文档：「帮我改写第三段」 → 自动改写\n\n发布文档：创建新文档或智能主页",
         "你：读取XX文档并帮我改写第三段\n优居虾：✅ 已读取文档内容，第三段已改写完成"),
    ]
    
    for icon, title, desc, demo in capabilities_detail:
        slide = prs.slides.add_slide(prs.slide_layouts[6])
        set_slide_bg_gradient(slide)
        
        # 章节标签
        idx = capabilities_detail.index((icon, title, desc, demo)) + 1
        add_section_tag(slide, f"能力详解 · 0{idx}", Inches(0.8), Inches(0.5))
        
        # 标题
        add_title_shape(slide, title, Inches(0.8), Inches(1), Inches(11.733), Inches(0.8), Pt(28))
        
        # 描述
        desc_box = slide.shapes.add_textbox(Inches(0.8), Inches(2), Inches(11.733), Inches(2.5))
        tf = desc_box.text_frame
        tf.word_wrap = True
        p = tf.paragraphs[0]
        p.text = desc
        p.font.size = Pt(14)
        p.font.color.rgb = TEXT_DARK
        p.font.name = "Microsoft YaHei"
        p.line_spacing = 1.5
        
        # Demo对话框（绿色背景）
        demo_bg = add_rounded_rect(slide, Inches(0.8), Inches(4.5), Inches(11.733), Inches(2.3), 
                                    LIGHT_GREEN, YOUJU_GREEN)
        
        demo_box = slide.shapes.add_textbox(Inches(1), Inches(4.7), Inches(11.333), Inches(2))
        tf = demo_box.text_frame
        tf.word_wrap = True
        p = tf.paragraphs[0]
        p.text = demo
        p.font.size = Pt(12)
        p.font.color.rgb = DARK_GREEN
        p.font.name = "Microsoft YaHei"
        p.line_spacing = 1.4
    
    # 第15-18页：店长实战场景
    manager_scenes = [
        ("☀️", "场景1：晨会数据速查", "早上9:00 · 晨会前5分钟", "👔 店长视角",
         "以前：打开系统 → 登录 → 选部门 → 选时间 → 导出数据 → 汇总 → 15-30分钟\n\n现在：打开企微 → 「昨天我们店的签单量和带看量是多少」 → 10秒",
         "店长：昨天我们南宁青秀店的签单量和带看量是多少？\n优居虾：南宁青秀店昨日数据 📊\n签单量：二手房3单 + 租赁5单 + 新房1单 = 9单\n带看量：18组（二手房12组 + 租赁4组 + 新房2组）\n环比上周同期：↑15%"),
        
        ("🌙", "场景2：自动日报推送", "每天晚上22:10 · 定时推送", "👔 店长视角",
         "设置定时任务 → 自动执行 → 生成日报 → 推送企微\n\n也可以随时手动查询：「今天的数据怎么样？」",
         "店长：帮我设置每天早上9点推送昨日业绩\n优居虾：✅ 已设置！每天早上9:00自动推送昨日业绩数据。"),
        
        ("📈", "场景3：门店业绩追踪", "随时查询 · 多维度数据", "👔 店长视角",
         "按时间维度：本月签单量 / 本季度各月对比 / 同比去年同期\n\n按业务维度：二手房vs租赁 / 各门店排名 / 各经纪人业绩\n\n按分析维度：转化率分析 / 带看成交比 / 线上成交占比",
         "店长：帮我分析一下本月为什么带看多但成交少\n优居虾：本月数据分析：\n带看：45组 | 成交：8单 | 转化率：17.8%\n问题：带看后跟进不及时，建议24小时内回访"),
        
        ("🎓", "场景4：新人培训知识库", "新人入职第一天", "👔 店长视角",
         "以前：老员工一对一教，占用时间；新人问问题，老员工不一定有空；培训资料散落\n\n现在：新人直接问优居虾，7×24在线答疑；制度流程随时可查；新人上手周期从1-2个月→1-2周",
         "新人：二手房交易流程是什么？第一步做什么？\n优居虾：二手房交易全流程（共7步）：\n1️⃣ 需求匹配 → 2️⃣ 带看 → 3️⃣ 议价签约 → 4️⃣ 资质审核 → 5️⃣ 贷款审批 → 6️⃣ 过户 → 7️⃣ 交房"),
    ]
    
    for icon, title, time, role, desc, demo in manager_scenes:
        slide = prs.slides.add_slide(prs.slide_layouts[6])
        set_slide_bg_gradient(slide)
        
        idx = manager_scenes.index((icon, title, time, role, desc, demo)) + 1
        add_section_tag(slide, f"第四章 · 店长实战场景", Inches(0.8), Inches(0.5))
        add_title_shape(slide, title, Inches(0.8), Inches(1), Inches(11.733), Inches(0.8), Pt(28))
        
        # 时间和角色
        meta = slide.shapes.add_textbox(Inches(0.8), Inches(1.8), Inches(11.733), Inches(0.5))
        tf = meta.text_frame
        p = tf.paragraphs[0]
        p.text = f"{icon} {time} · {role}"
        p.font.size = Pt(14)
        p.font.color.rgb = YOUJU_GREEN
        p.font.name = "Microsoft YaHei"
        
        # 描述
        desc_box = slide.shapes.add_textbox(Inches(0.8), Inches(2.5), Inches(11.733), Inches(2.5))
        tf = desc_box.text_frame
        tf.word_wrap = True
        p = tf.paragraphs[0]
        p.text = desc
        p.font.size = Pt(13)
        p.font.color.rgb = TEXT_DARK
        p.font.name = "Microsoft YaHei"
        p.line_spacing = 1.5
        
        # Demo
        demo_bg = add_rounded_rect(slide, Inches(0.8), Inches(5), Inches(11.733), Inches(1.8),
                                    LIGHT_GREEN, YOUJU_GREEN)
        demo_box = slide.shapes.add_textbox(Inches(1), Inches(5.2), Inches(11.333), Inches(1.4))
        tf = demo_box.text_frame
        tf.word_wrap = True
        p = tf.paragraphs[0]
        p.text = demo
        p.font.size = Pt(11)
        p.font.color.rgb = DARK_GREEN
        p.font.name = "Microsoft YaHei"
        p.line_spacing = 1.3
    
    # 第19-22页：经纪人实战场景
    agent_scenes = [
        ("📱", "场景1：数据随时查（不跑断腿）", "外勤路上 / 客户面前", "🏃 经纪人视角",
         "带看路上查数据：「这个小区上个月成交了多少套？均价多少？」\n\n谈单时查竞品：「周边3公里内有哪些同价位小区？」\n\n核心价值：不用回公司查系统，手机上一个企微对话搞定。",
         "你：这个小区上个月成交了多少套？均价多少？\n优居虾：XX小区上月数据：\n成交：12套 | 均价：15,800元/㎡\n环比：↑8% | 成交周期：平均23天"),
        
        ("✍️", "场景2：房源文案秒生成", "拿到新房源，快速出推广文案", "🏃 经纪人视角",
         "以前：憋30分钟写一段文案\n\n现在：说一句话 → 10秒出3版（朋友圈版 + 58同城版 + 私聊版）\n\n效率提升：30分钟 → 10秒，↑99%",
         "你：帮我写一套青秀区XX小区120㎡三居室的房源推广文案\n优居虾：生成3版——\n📱 朋友圈版：短文案，emoji丰富\n🌐 58同城版：详细参数，专业描述\n💬 私聊版：一对一沟通话术"),
        
        ("🎉", "场景3：成交喜报自动生成", "签单了！快速生成喜报发群里", "🏃 经纪人视角",
         "以前：打开PS → 找模板 → 改文字 → 导出 → 发群，15分钟\n\n现在：说一句话 → 自动生成，10秒\n\n效率提升：15分钟 → 10秒，↓98%",
         "你：帮我生成一个成交喜报：今天签了青秀区XX小区三居室，客户张先生，成交价128万\n优居虾：✅ 喜报已生成！\n🎨 海报版：精美图片，可直接发群\n💬 文字版：文字喜报，适合群内播报"),
        
        ("📱", "场景4：朋友圈文案不憋半天", "每天发朋友圈，不再词穷", "🏃 经纪人视角",
         "房源推荐：「写一条学区房推荐的朋友圈」 → 带emoji + 核心卖点\n\n市场动态：「写一条南宁楼市回暖的朋友圈」 → 数据支撑 + 专业观点\n\n个人IP：「写一条展示专业度的朋友圈」 → 案例分享 + 服务承诺",
         "你：写一条学区房推荐的朋友圈\n优居虾：🏠 青秀区学区房推荐\n🎓 对口XX小学，步行5分钟\n🚇 地铁口500米，通勤便利\n💰 89㎡三房，总价128万\n📞 看房热线：138-xxxx-xxxx"),
    ]
    
    for icon, title, time, role, desc, demo in agent_scenes:
        slide = prs.slides.add_slide(prs.slide_layouts[6])
        set_slide_bg_gradient(slide)
        
        idx = agent_scenes.index((icon, title, time, role, desc, demo)) + 1
        add_section_tag(slide, f"第五章 · 经纪人实战场景", Inches(0.8), Inches(0.5))
        add_title_shape(slide, title, Inches(0.8), Inches(1), Inches(11.733), Inches(0.8), Pt(28))
        
        # 时间和角色
        meta = slide.shapes.add_textbox(Inches(0.8), Inches(1.8), Inches(11.733), Inches(0.5))
        tf = meta.text_frame
        p = tf.paragraphs[0]
        p.text = f"{icon} {time} · {role}"
        p.font.size = Pt(14)
        p.font.color.rgb = YOUJU_GREEN
        p.font.name = "Microsoft YaHei"
        
        # 描述
        desc_box = slide.shapes.add_textbox(Inches(0.8), Inches(2.5), Inches(11.733), Inches(2.5))
        tf = desc_box.text_frame
        tf.word_wrap = True
        p = tf.paragraphs[0]
        p.text = desc
        p.font.size = Pt(13)
        p.font.color.rgb = TEXT_DARK
        p.font.name = "Microsoft YaHei"
        p.line_spacing = 1.5
        
        # Demo
        demo_bg = add_rounded_rect(slide, Inches(0.8), Inches(5), Inches(11.733), Inches(1.8),
                                    LIGHT_GREEN, YOUJU_GREEN)
        demo_box = slide.shapes.add_textbox(Inches(1), Inches(5.2), Inches(11.333), Inches(1.4))
        tf = demo_box.text_frame
        tf.word_wrap = True
        p = tf.paragraphs[0]
        p.text = demo
        p.font.size = Pt(11)
        p.font.color.rgb = DARK_GREEN
        p.font.name = "Microsoft YaHei"
        p.line_spacing = 1.3
    
    # 第23页：对比表
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_slide_bg_gradient(slide)
    add_section_tag(slide, "第六章 · 用数字说话", Inches(0.8), Inches(0.5))
    add_title_shape(slide, "传统模式 vs AI辅助", Inches(0.8), Inches(1), Inches(11.733), Inches(0.8), Pt(32))
    
    # 表格
    table_data = [
        ("场景", "传统模式", "AI辅助模式", "提升"),
        ("查数据", "找人要、等半天", "问一句秒出", "↓95%时间"),
        ("写房源文案", "憋30分钟", "10秒出3版", "↓99%时间"),
        ("新人培训", "老带新1-2个月", "AI答疑1-2周上手", "↓75%周期"),
        ("建智能表格", "手动建15分钟", "一句话创建", "↓95%时间"),
        ("日报制作", "手工汇总1-2小时", "AI自动生成", "↓95%时间"),
        ("成交喜报", "设计15分钟", "一句话生成", "↓98%时间"),
        ("知识查询", "翻文件/问人", "秒回", "↓99%时间"),
    ]
    
    # 手动绘制表格
    row_height = Inches(0.5)
    col_widths = [Inches(2), Inches(3.5), Inches(3.5), Inches(2.5)]
    start_y = Inches(2.2)
    
    for row_idx, row_data in enumerate(table_data):
        y = start_y + row_idx * row_height
        x = Inches(0.8)
        
        # 行背景
        if row_idx == 0:
            bg_color = YOUJU_GREEN
            text_color = WHITE
        else:
            bg_color = WHITE if row_idx % 2 == 0 else LIGHT_GREEN
            text_color = TEXT_DARK
        
        for col_idx, cell_text in enumerate(row_data):
            w = col_widths[col_idx]
            
            # 单元格背景
            cell = add_rounded_rect(slide, x, y, w - Pt(2), row_height - Pt(2), bg_color)
            
            # 文字
            text_box = slide.shapes.add_textbox(x + Pt(8), y + Pt(4), w - Pt(16), row_height - Pt(8))
            tf = text_box.text_frame
            tf.word_wrap = True
            p = tf.paragraphs[0]
            p.text = cell_text
            p.font.size = Pt(11 if row_idx == 0 else 10)
            p.font.bold = (row_idx == 0)
            p.font.color.rgb = text_color
            p.font.name = "Microsoft YaHei"
            
            x += w
    
    # 底部总结
    summary = slide.shapes.add_textbox(Inches(0.8), Inches(6.5), Inches(11.733), Inches(0.6))
    tf = summary.text_frame
    p = tf.paragraphs[0]
    p.text = "AI不是替代人，而是把人从重复性、低价值的琐事中解放出来，让你把时间花在真正产出价值的事情上。"
    p.font.size = Pt(13)
    p.font.bold = True
    p.font.color.rgb = YOUJU_GREEN
    p.font.name = "Microsoft YaHei"
    p.alignment = PP_ALIGN.CENTER
    
    # 第24页：真实案例
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_slide_bg_gradient(slide)
    add_section_tag(slide, "第六章 · 用数字说话", Inches(0.8), Inches(0.5))
    add_title_shape(slide, "真实案例", Inches(0.8), Inches(1), Inches(11.733), Inches(0.8), Pt(32))
    
    cases = [
        ("📊 数据查询", "店长日报时间缩短", "某门店店长用AI查数据，日报制作从每天1-2小时变成3分钟自动生成", "↓ 95% 时间"),
        ("✍️ 文案生成", "经纪人文案效率提升", "经纪人用AI生成房源文案，从每天憋30分钟变成10秒出3版", "↓ 99% 时间"),
        ("🔍 知识检索", "新人上手加速", "新人用AI随时答疑，独立接客时间从30天缩短到7天", "↓ 77% 周期"),
        ("📋 表格管理", "智能表格快速创建", "店长用AI一句话创建客户跟进表，从15分钟变成10秒", "↓ 99% 时间"),
    ]
    
    for i, (tag, title, desc, result) in enumerate(cases):
        row = i // 2
        col = i % 2
        left = Inches(0.8 + col * 6.2)
        top = Inches(2.2 + row * 2.5)
        
        # 卡片
        add_card(slide, left, top, Inches(5.8), Inches(2.2), title, desc + "\n\n" + result)
    
    # 第25页：能力诚实清单
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_slide_bg_gradient(slide)
    add_section_tag(slide, "第七章 · 诚实清单", Inches(0.8), Inches(0.5))
    add_title_shape(slide, "能做的 · 不能做的 · 规划中", Inches(0.8), Inches(1), Inches(11.733), Inches(0.8), Pt(28))
    add_subtitle_shape(slide, "实事求是，不画大饼", Inches(0.8), Inches(1.7), Inches(11.733), Inches(0.4), Pt(12))
    
    # 三栏
    honest_sections = [
        ("✅ 已经能做的", [
            "📊 数据查询：问一句出报表",
            "📋 智能表格管理：建表/读写/管理",
            "✍️ 文案生成：房源/朋友圈/日报",
            "🔍 知识检索：制度/流程/培训",
            "⚡ 自动化任务：定时推送/日报",
            "📄 文档处理：读取/编辑/发布",
        ], RgbColor(0x22, 0xC5, 0x5E)),
        
        ("❌ 目前做不了的", [
            "🏠 房源精准匹配（需对接房源系统）",
            "📞 客户跟进自动提醒（需CRM对接）",
            "🔄 完整闭环工作流（各系统未打通）",
            "📹 视频/图片智能识别",
        ], RgbColor(0xEF, 0x44, 0x44)),
        
        ("🔄 规划中的", [
            "🏠 房源智能推荐（正在对接房源数据）",
            "📞 客户跟进提醒（正在对接CRM）",
            "📊 更多数据维度（正在扩展数据源）",
            "🤖 更多自动化场景（持续迭代）",
        ], RgbColor(0x3B, 0x82, 0xF6)),
    ]
    
    for i, (title, items, color) in enumerate(honest_sections):
        left = Inches(0.8 + i * 4.2)
        top = Inches(2.3)
        width = Inches(3.9)
        height = Inches(3.8)
        
        # 卡片背景
        bg = add_rounded_rect(slide, left, top, width, height, WHITE)
        
        # 标题
        title_box = slide.shapes.add_textbox(left + Pt(12), top + Pt(12), width - Pt(24), Pt(30))
        tf = title_box.text_frame
        p = tf.paragraphs[0]
        p.text = title
        p.font.size = Pt(16)
        p.font.bold = True
        p.font.color.rgb = color
        p.font.name = "Microsoft YaHei"
        
        # 列表项
        y = top + Pt(50)
        for item in items:
            item_box = slide.shapes.add_textbox(left + Pt(12), y, width - Pt(24), Pt(50))
            tf = item_box.text_frame
            tf.word_wrap = True
            p = tf.paragraphs[0]
            p.text = item
            p.font.size = Pt(11)
            p.font.color.rgb = TEXT_DARK
            p.font.name = "Microsoft YaHei"
            y += Pt(55)
    
    # 底部金句
    quote = slide.shapes.add_textbox(Inches(0.8), Inches(6.3), Inches(11.733), Inches(0.6))
    tf = quote.text_frame
    p = tf.paragraphs[0]
    p.text = '"不吹牛，不画饼。能做什么就说什么，不能做什么也直接说。"'
    p.font.size = Pt(14)
    p.font.bold = True
    p.font.color.rgb = YOUJU_GREEN
    p.font.name = "Microsoft YaHei"
    p.alignment = PP_ALIGN.CENTER
    
    # 第26页：如何开始
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_slide_bg_gradient(slide)
    add_section_tag(slide, "第八章 · 落地", Inches(0.8), Inches(0.5))
    add_title_shape(slide, "如何开始用优居虾？", Inches(0.8), Inches(1), Inches(11.733), Inches(0.8), Pt(32))
    add_subtitle_shape(slide, "3步上手，零门槛", Inches(0.8), Inches(1.7), Inches(11.733), Inches(0.4), Pt(14))
    
    steps = [
        ("1", "打开企业微信", "就是你每天都在用的那个企微\n不需要下载任何东西"),
        ("2", "找到优居虾", "在企微应用列表或聊天中找到「优居虾」\n就像找一个同事一样"),
        ("3", "直接对话", "说人话，用自然语言\n「帮我查一下...」「帮我写一个...」"),
    ]
    
    for i, (num, title, desc) in enumerate(steps):
        left = Inches(1 + i * 4.2)
        top = Inches(2.5)
        
        # 步骤卡片
        add_card(slide, left, top, Inches(3.8), Inches(2.5), title, desc)
        
        # 编号（大）
        num_box = slide.shapes.add_textbox(left + Inches(1.5), top - Inches(0.3), Inches(0.8), Inches(0.8))
        tf = num_box.text_frame
        p = tf.paragraphs[0]
        p.text = num
        p.font.size = Pt(48)
        p.font.bold = True
        p.font.color.rgb = YOUJU_GREEN
        p.font.name = "Microsoft YaHei"
        p.alignment = PP_ALIGN.CENTER
    
    # 使用建议
    tip_bg = add_rounded_rect(slide, Inches(0.8), Inches(5.3), Inches(11.733), Inches(1.5),
                               LIGHT_GREEN, YOUJU_GREEN)
    tip_box = slide.shapes.add_textbox(Inches(1), Inches(5.5), Inches(11.333), Inches(1.1))
    tf = tip_box.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = "💡 使用建议：从你最痛的场景开始试——觉得查数据麻烦？→ 先试数据查询。觉得写文案头疼？→ 先试文案生成。觉得新人培训累？→ 先试知识检索。一个一个场景试，用顺手了再加。"
    p.font.size = Pt(12)
    p.font.color.rgb = DARK_GREEN
    p.font.name = "Microsoft YaHei"
    p.line_spacing = 1.4
    
    # 第27页：工作坊预热
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_slide_bg_gradient(slide)
    add_section_tag(slide, "第八章 · 17:01 工作坊预热", Inches(0.8), Inches(0.5))
    add_title_shape(slide, "待会你可以试的场景", Inches(0.8), Inches(1), Inches(11.733), Inches(0.8), Pt(32))
    add_subtitle_shape(slide, "选一个你自己的真实场景，在现场试一下",
                       Inches(0.8), Inches(1.7), Inches(11.733), Inches(0.4), Pt(14))
    
    workshop_items = [
        ("1", "📊 数据查询", "帮我查一下南宁战区上个月的签单数据"),
        ("2", "✍️ 文案生成", "帮我写一套XX小区的房源推广文案，发朋友圈用的"),
        ("3", "🔍 知识检索", "二手房交易流程是什么？需要哪些材料？"),
        ("4", "📋 智能表格", "帮我建一个客户跟进表，包含姓名、电话、需求、状态"),
    ]
    
    for i, (num, title, desc) in enumerate(workshop_items):
        left = Inches(1.5 + (i % 2) * 6)
        top = Inches(2.5 + (i // 2) * 2)
        
        # 编号圆圈
        circle = slide.shapes.add_shape(MSO_SHAPE.OVAL, left, top + Pt(4), Pt(32), Pt(32))
        circle.fill.solid()
        circle.fill.fore_color.rgb = YOUJU_GREEN
        circle.line.fill.background()
        
        num_box = slide.shapes.add_textbox(left, top + Pt(4), Pt(32), Pt(32))
        tf = num_box.text_frame
        p = tf.paragraphs[0]
        p.text = num
        p.font.size = Pt(14)
        p.font.bold = True
        p.font.color.rgb = WHITE
        p.font.name = "Microsoft YaHei"
        p.alignment = PP_ALIGN.CENTER
        
        # 标题和描述
        title_box = slide.shapes.add_textbox(left + Pt(40), top, Inches(5), Pt(30))
        tf = title_box.text_frame
        p = tf.paragraphs[0]
        p.text = title
        p.font.size = Pt(16)
        p.font.bold = True
        p.font.color.rgb = TEXT_DARK
        p.font.name = "Microsoft YaHei"
        
        desc_box = slide.shapes.add_textbox(left + Pt(40), top + Pt(30), Inches(5), Pt(40))
        tf = desc_box.text_frame
        tf.word_wrap = True
        p = tf.paragraphs[0]
        p.text = desc
        p.font.size = Pt(12)
        p.font.color.rgb = TEXT_GRAY
        p.font.name = "Microsoft YaHei"
    
    # 提示
    tip = slide.shapes.add_textbox(Inches(0.8), Inches(6.3), Inches(11.733), Inches(0.6))
    tf = tip.text_frame
    p = tf.paragraphs[0]
    p.text = "💡 提示：带上你自己的真实场景来试！越真实越有感觉。"
    p.font.size = Pt(14)
    p.font.bold = True
    p.font.color.rgb = YOUJU_GREEN
    p.font.name = "Microsoft YaHei"
    p.alignment = PP_ALIGN.CENTER
    
    # 第28页：Q&A
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_slide_bg_gradient(slide)
    add_section_tag(slide, "第八章 · 互动体验", Inches(0.8), Inches(0.5))
    add_title_shape(slide, "Q&A + 现场体验", Inches(0.8), Inches(1), Inches(11.733), Inches(0.8), Pt(36))
    
    # 大图标
    icon = slide.shapes.add_textbox(Inches(5.5), Inches(2), Inches(2), Inches(1))
    tf = icon.text_frame
    p = tf.paragraphs[0]
    p.text = "💬"
    p.font.size = Pt(72)
    p.alignment = PP_ALIGN.CENTER
    
    # 副标题
    sub = slide.shapes.add_textbox(Inches(0.8), Inches(3.2), Inches(11.733), Inches(0.6))
    tf = sub.text_frame
    p = tf.paragraphs[0]
    p.text = "现在，轮到你提问了"
    p.font.size = Pt(28)
    p.font.bold = True
    p.font.color.rgb = TEXT_DARK
    p.font.name = "Microsoft YaHei"
    p.alignment = PP_ALIGN.CENTER
    
    # 三个选项
    qa_options = [
        ("❓", "开放提问", "关于AI、关于优居虾、关于房产中介的任何问题"),
        ("🎯", "现场演示", "当场出题，优居虾实时回答——看它能不能接住"),
        ("📱", "打开企微体验", "现在就打开企业微信，和优居虾对话试试"),
    ]
    
    for i, (icon, title, desc) in enumerate(qa_options):
        left = Inches(1 + i * 4.2)
        top = Inches(4.2)
        add_card(slide, left, top, Inches(3.8), Inches(1.8), title, desc, icon)
    
    # 第29页：致谢
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_slide_bg_gradient(slide)
    
    # 图标
    icon = slide.shapes.add_textbox(Inches(5.5), Inches(1.5), Inches(2), Inches(1))
    tf = icon.text_frame
    p = tf.paragraphs[0]
    p.text = "🦐"
    p.font.size = Pt(64)
    p.alignment = PP_ALIGN.CENTER
    
    # 标题
    title = slide.shapes.add_textbox(Inches(0.8), Inches(2.8), Inches(11.733), Inches(0.8))
    tf = title.text_frame
    p = tf.paragraphs[0]
    p.text = "感谢聆听"
    p.font.size = Pt(44)
    p.font.bold = True
    p.font.color.rgb = YOUJU_GREEN
    p.font.name = "Microsoft YaHei"
    p.alignment = PP_ALIGN.CENTER
    
    # 副标题
    sub = slide.shapes.add_textbox(Inches(0.8), Inches(3.8), Inches(11.733), Inches(0.5))
    tf = sub.text_frame
    p = tf.paragraphs[0]
    p.text = "AI时代不是未来，是现在。"
    p.font.size = Pt(24)
    p.font.color.rgb = TEXT_GRAY
    p.font.name = "Microsoft YaHei"
    p.alignment = PP_ALIGN.CENTER
    
    # 金句
    quote = slide.shapes.add_textbox(Inches(0.8), Inches(4.5), Inches(11.733), Inches(0.6))
    tf = quote.text_frame
    p = tf.paragraphs[0]
    p.text = '"今天不用，明天就被用了AI的人超越。"'
    p.font.size = Pt(18)
    p.font.color.rgb = DARK_GREEN
    p.font.name = "Microsoft YaHei"
    p.alignment = PP_ALIGN.CENTER
    
    # 底部信息
    footer = slide.shapes.add_textbox(Inches(0.8), Inches(5.8), Inches(11.733), Inches(1.2))
    tf = footer.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = "接下来：美丽 · 人才管理AI\n17:01 工作坊实操 · 17:51 第一天小结 + 合影\n\n主讲 · 天问（冉启荣）\n优居虾（UClaw） · 2026年6月29日"
    p.font.size = Pt(14)
    p.font.color.rgb = TEXT_LIGHT
    p.font.name = "Microsoft YaHei"
    p.alignment = PP_ALIGN.CENTER
    p.line_spacing = 1.5
    
    # 保存
    output_path = "/root/.openclaw/workspace/presentation/优居虾_AI效率革命_优居风格.pptx"
    prs.save(output_path)
    print(f"PPT已生成: {output_path}")
    print(f"总页数: {len(prs.slides)}")
    
    return output_path

if __name__ == "__main__":
    create_presentation()
