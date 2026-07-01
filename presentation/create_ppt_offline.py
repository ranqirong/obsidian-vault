#!/usr/bin/env python3
"""
优居虾培训课件PPT生成器 - 线下业务提效场景版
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
    fill.gradient_angle = 270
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
    return shape

def add_card(slide, left, top, width, height, title, content, icon=""):
    """添加卡片元素"""
    # 阴影层
    shadow = add_rounded_rect(slide, left + Pt(2), top + Pt(2), width, height,
                              RgbColor(0xE0, 0xE0, 0xE0))
    
    # 主卡片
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
    """添加章节标签"""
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
    """创建线下业务提效场景版PPT"""
    prs = Presentation()
    prs.slide_width = Inches(13.333)  # 16:9
    prs.slide_height = Inches(7.5)
    
    # ===== 第1页：封面 =====
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_slide_bg_gradient(slide)
    
    # 图标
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
    p.text = "AI赋能线下业务提效"
    p.font.size = Pt(48)
    p.font.bold = True
    p.font.color.rgb = YOUJU_GREEN
    p.font.name = "Microsoft YaHei"
    p.alignment = PP_ALIGN.CENTER
    
    # 副标题
    subtitle = slide.shapes.add_textbox(Inches(1), Inches(4.2), Inches(11.333), Inches(0.6))
    tf = subtitle.text_frame
    p = tf.paragraphs[0]
    p.text = "带看 · 面谈 · 签约 · 门店运营"
    p.font.size = Pt(24)
    p.font.color.rgb = TEXT_GRAY
    p.font.name = "Microsoft YaHei"
    p.alignment = PP_ALIGN.CENTER
    
    # 主讲人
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
    
    toc_items = [
        ("01", "线下业务痛点", "带看/面谈/签约中的低效环节"),
        ("02", "AI能做什么", "6大线下提效能力"),
        ("03", "带看前准备", "3个AI提效场景"),
        ("04", "带看现场", "3个AI提效场景"),
        ("05", "客户面谈", "3个AI提效场景"),
        ("06", "签约现场", "3个AI提效场景"),
        ("07", "门店运营", "店长日常提效"),
        ("08", "效率对比", "用数字说话"),
        ("09", "诚实清单", "能做/不能做/规划中"),
    ]
    
    for i, (num, title, desc) in enumerate(toc_items):
        row = i // 3
        col = i % 3
        left = Inches(0.8 + col * 4.2)
        top = Inches(1.5 + row * 1.8)
        
        num_box = slide.shapes.add_textbox(left, top, Inches(0.8), Inches(0.6))
        tf = num_box.text_frame
        p = tf.paragraphs[0]
        p.text = num
        p.font.size = Pt(32)
        p.font.bold = True
        p.font.color.rgb = YOUJU_GREEN
        p.font.name = "Microsoft YaHei"
        
        title_box = slide.shapes.add_textbox(left + Inches(0.9), top, Inches(3), Inches(0.5))
        tf = title_box.text_frame
        p = tf.paragraphs[0]
        p.text = title
        p.font.size = Pt(18)
        p.font.bold = True
        p.font.color.rgb = TEXT_DARK
        p.font.name = "Microsoft YaHei"
        
        desc_box = slide.shapes.add_textbox(left + Inches(0.9), top + Inches(0.5), Inches(3), Inches(0.6))
        tf = desc_box.text_frame
        p = tf.paragraphs[0]
        p.text = desc
        p.font.size = Pt(12)
        p.font.color.rgb = TEXT_GRAY
        p.font.name = "Microsoft YaHei"
    
    # ===== 第3页：线下业务痛点 =====
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_slide_bg_gradient(slide)
    add_section_tag(slide, "第一章 · 线下业务痛点", Inches(0.8), Inches(0.5))
    add_title_shape(slide, "线下作业中的低效环节", Inches(0.8), Inches(1), Inches(11.733), Inches(0.8), Pt(32))
    
    pain_points = [
        ("📍", "带看前", "找房源资料慢、准备不充分、路线规划靠经验"),
        ("🚗", "带看路上", "客户问周边配套答不上来、竞品对比没数据"),
        ("🏠", "带看现场", "房源细节记不住、客户问题答不准"),
        ("💬", "面谈时", "价格谈判没依据、政策解释不清楚"),
        ("✍️", "签约时", "材料清单记不住、流程步骤搞不清"),
        ("📋", "回店后", "写跟进记录慢、填表格繁琐、日报总结耗时间"),
    ]
    
    for i, (icon, title, desc) in enumerate(pain_points):
        row = i // 3
        col = i % 3
        left = Inches(0.8 + col * 4.2)
        top = Inches(2.2 + row * 2.3)
        add_card(slide, left, top, Inches(3.9), Inches(2), title, desc, icon)
    
    # ===== 第4页：AI能做什么（线下场景） =====
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_slide_bg_gradient(slide)
    add_section_tag(slide, "第二章 · AI能做什么", Inches(0.8), Inches(0.5))
    add_title_shape(slide, "6大线下提效能力", Inches(0.8), Inches(1), Inches(11.733), Inches(0.8), Pt(32))
    
    capabilities = [
        ("📊", "现场数据查询", "客户问什么，秒回什么", "带看现场查成交数据、查竞品、查政策"),
        ("📋", "智能表格管理", "客户信息随手记", "现场录入客户信息，自动整理归类"),
        ("✍️", "文案即时生成", "跟进记录秒写", "带看后自动生成跟进话术和记录"),
        ("🔍", "知识随身查", "政策流程随时问", "签约现场查材料清单、查流程步骤"),
        ("⚡", "自动化日报", "回店自动汇总", "一天工作自动汇总成日报"),
        ("🎨", "物料快速生成", "海报文案秒出", "成交喜报、推广海报现场生成"),
    ]
    
    for i, (icon, title, desc, scene) in enumerate(capabilities):
        row = i // 3
        col = i % 3
        left = Inches(0.8 + col * 4.2)
        top = Inches(2.2 + row * 2.3)
        add_card(slide, left, top, Inches(3.9), Inches(2), title, desc + "\n\n💡 " + scene, icon)
    
    # ===== 第5-7页：带看前准备（3个场景） =====
    before_showing = [
        ("📍", "场景1：带看路线智能规划", "出发前5分钟",
         "以前：凭经验规划路线，容易绕路、时间估算不准\n\n现在：告诉AI要看的3个小区，自动规划最优路线和时间",
         "经纪人：今天要带客户看青秀区的3个小区，帮我规划一下路线\nAI：最优路线规划——\n1️⃣ XX花园（9:00-9:30）→ 2️⃣ XX苑（9:45-10:15）→ 3️⃣ XX湾（10:30-11:00）\n预计总用时2小时，中途15分钟转场"),
        
        ("📋", "场景2：客户信息快速建档", "见客户前", 
         "以前：纸质记录容易丢、Excel整理慢、客户信息分散\n\n现在：现场手机录入，自动同步智能表格",
         "经纪人：帮我建一个客户跟进表，字段：姓名、电话、需求区域、预算、意向度、跟进记录\nAI：✅ 已创建「客户跟进表」，子表：客户列表，字段6个\n现在可以直接录入：「新增客户：张三，138xxxx，青秀区，预算100万，意向度高」"),
        
        ("📊", "场景3：房源数据现场调取", "去带看路上",
         "以前：客户问「这个小区上月成交多少套」，答不上来\n\n现在：手机一查，秒回准确数据",
         "客户：这个小区最近成交怎么样？\n经纪人：（手机查）XX小区近30天成交数据：\n成交12套，均价15,800元/㎡，平均成交周期23天\n环比上月：成交量↑20%，价格持平"),
    ]
    
    for icon, title, time, desc, demo in before_showing:
        slide = prs.slides.add_slide(prs.slide_layouts[6])
        set_slide_bg_gradient(slide)
        
        idx = before_showing.index((icon, title, time, desc, demo)) + 1
        add_section_tag(slide, f"第三章 · 带看前准备", Inches(0.8), Inches(0.5))
        add_title_shape(slide, title, Inches(0.8), Inches(1), Inches(11.733), Inches(0.8), Pt(28))
        
        # 时间标签
        time_box = slide.shapes.add_textbox(Inches(0.8), Inches(1.8), Inches(11.733), Inches(0.5))
        tf = time_box.text_frame
        p = tf.paragraphs[0]
        p.text = f"{icon} {time}"
        p.font.size = Pt(14)
        p.font.color.rgb = YOUJU_GREEN
        p.font.name = "Microsoft YaHei"
        
        # 描述
        desc_box = slide.shapes.add_textbox(Inches(0.8), Inches(2.4), Inches(11.733), Inches(2))
        tf = desc_box.text_frame
        tf.word_wrap = True
        p = tf.paragraphs[0]
        p.text = desc
        p.font.size = Pt(14)
        p.font.color.rgb = TEXT_DARK
        p.font.name = "Microsoft YaHei"
        p.line_spacing = 1.5
        
        # Demo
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
    
    # ===== 第8-10页：带看现场（3个场景） =====
    during_showing = [
        ("🏠", "场景4：房源细节即时查询", "站在房子里",
         "以前：客户问「这房子物业费多少」「车位配比多少」，答不上来\n\n现在：现场手机查，秒回专业答案",
         "客户：这个小区物业费多少？车位配比呢？\n经纪人：（手机查）XX花园：\n物业费：2.5元/㎡/月\n车位配比：1:1.2，月租300元\n绿化率：35%，容积率：2.5"),
        
        ("📍", "场景5：周边配套现场介绍", "客户问周边",
         "以前：客户问「附近有什么学校/医院/商场」，只能凭印象说\n\n现在：现场查，准确说出距离和配套",
         "客户：附近有什么学校？\n经纪人：（手机查）周边教育资源：\n🎓 小学：XX小学（500米，步行7分钟）\n🎓 中学：XX中学（1.2公里，车程5分钟）\n🎓 幼儿园：XX幼儿园（300米，步行4分钟）"),
        
        ("💬", "场景6：竞品房源现场对比", "客户要对比",
         "以前：客户说「我想对比一下旁边那个小区」，只能凭印象说\n\n现在：现场调出竞品数据，客观对比",
         "客户：这个和旁边XX苑比怎么样？\n经纪人：（手机查）客观对比——\nXX花园 vs XX苑：\n价格：15,800 vs 16,500（↓4%）\n房龄：2018年 vs 2015年\n绿化：35% vs 30%\n优势：更新、更便宜、绿化更好"),
    ]
    
    for icon, title, time, desc, demo in during_showing:
        slide = prs.slides.add_slide(prs.slide_layouts[6])
        set_slide_bg_gradient(slide)
        
        idx = during_showing.index((icon, title, time, desc, demo)) + 1
        add_section_tag(slide, f"第四章 · 带看现场", Inches(0.8), Inches(0.5))
        add_title_shape(slide, title, Inches(0.8), Inches(1), Inches(11.733), Inches(0.8), Pt(28))
        
        time_box = slide.shapes.add_textbox(Inches(0.8), Inches(1.8), Inches(11.733), Inches(0.5))
        tf = time_box.text_frame
        p = tf.paragraphs[0]
        p.text = f"{icon} {time}"
        p.font.size = Pt(14)
        p.font.color.rgb = YOUJU_GREEN
        p.font.name = "Microsoft YaHei"
        
        desc_box = slide.shapes.add_textbox(Inches(0.8), Inches(2.4), Inches(11.733), Inches(2))
        tf = desc_box.text_frame
        tf.word_wrap = True
        p = tf.paragraphs[0]
        p.text = desc
        p.font.size = Pt(14)
        p.font.color.rgb = TEXT_DARK
        p.font.name = "Microsoft YaHei"
        p.line_spacing = 1.5
        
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
    
    # ===== 第11-13页：客户面谈（3个场景） =====
    negotiation = [
        ("💰", "场景7：价格谈判数据支撑", "谈价格时",
         "以前：客户说「太贵了」，只能凭感觉降价\n\n现在：现场调出真实成交数据，有理有据谈",
         "客户：这个价格太贵了，能便宜点吗？\n经纪人：（手机查）这个小区近3个月成交数据：\n同户型成交价：125-132万\n当前报价：128万（处于中间价位）\n议价空间：约2-3万\n建议：如果诚心买，可以谈到125万左右"),
        
        ("📋", "场景8：政策解读即时查询", "客户问政策",
         "以前：客户问「现在首付比例多少」「公积金贷款政策」，解释不清\n\n现在：现场查最新政策，准确回答",
         "客户：现在首付比例是多少？公积金贷款能贷多少？\n经纪人：（手机查）最新政策：\n首付比例：首套20%，二套30%\n公积金贷款：单人最高60万，双人最高100万\n利率：首套3.1%，二套3.575%"),
        
        ("⏰", "场景9：交易流程现场讲解", "客户问流程",
         "以前：口头讲流程，客户听的一知半解\n\n现在：现场调出完整流程图，一步步讲清楚",
         "客户：买这个房子整个流程是怎样的？要多久？\n经纪人：（手机展示）二手房交易全流程：\n1️⃣ 签约定房（1天）→ 2️⃣ 资质审核（3-5天）→ 3️⃣ 贷款审批（7-15天）\n→ 4️⃣ 过户（1天）→ 5️⃣ 抵押（3-5天）→ 6️⃣ 放款（3-5天）→ 7️⃣ 交房\n总用时：约1-2个月"),
    ]
    
    for icon, title, time, desc, demo in negotiation:
        slide = prs.slides.add_slide(prs.slide_layouts[6])
        set_slide_bg_gradient(slide)
        
        idx = negotiation.index((icon, title, time, desc, demo)) + 1
        add_section_tag(slide, f"第五章 · 客户面谈", Inches(0.8), Inches(0.5))
        add_title_shape(slide, title, Inches(0.8), Inches(1), Inches(11.733), Inches(0.8), Pt(28))
        
        time_box = slide.shapes.add_textbox(Inches(0.8), Inches(1.8), Inches(11.733), Inches(0.5))
        tf = time_box.text_frame
        p = tf.paragraphs[0]
        p.text = f"{icon} {time}"
        p.font.size = Pt(14)
        p.font.color.rgb = YOUJU_GREEN
        p.font.name = "Microsoft YaHei"
        
        desc_box = slide.shapes.add_textbox(Inches(0.8), Inches(2.4), Inches(11.733), Inches(2))
        tf = desc_box.text_frame
        tf.word_wrap = True
        p = tf.paragraphs[0]
        p.text = desc
        p.font.size = Pt(14)
        p.font.color.rgb = TEXT_DARK
        p.font.name = "Microsoft YaHei"
        p.line_spacing = 1.5
        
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
    
    # ===== 第14-16页：签约现场（3个场景） =====
    signing = [
        ("📋", "场景10：签约材料清单查询", "签约前",
         "以前：材料清单记不住，漏带东西来回跑\n\n现在：现场查清单，一次性带齐",
         "经纪人：二手房签约需要带什么材料？\nAI：买卖双方需准备材料——\n卖方：身份证、房产证、契税票、银行卡\n买方：身份证、户口本、婚姻证明、收入证明、银行流水\n其他：定金收据、中介费收据\n⚠️ 提醒：所有原件+复印件各2份"),
        
        ("✍️", "场景11：合同条款即时解读", "签约时",
         "以前：客户问「这条款什么意思」，解释不清楚\n\n现在：现场查条款解释，专业回答",
         "客户：这个违约责任条款是什么意思？\n经纪人：（手机查）违约责任条款解读：\n买方违约：定金不退，需支付中介费\n卖方违约：双倍返还定金，支付中介费\n建议：签约前确认好贷款资质，避免违约"),
        
        ("🎉", "场景12：成交喜报现场生成", "签完约",
         "以前：回店才能做喜报，错过最佳传播时机\n\n现在：现场生成，当场发群",
         "经纪人：刚签了青秀区XX花园三居室，客户李先生，成交价128万，帮我生成喜报\nAI：✅ 喜报已生成！\n🎨 海报版：精美图片，可直接发工作群\n💬 文字版：「🎉 喜报！成功签约XX花园三居室，成交价128万，感谢客户信任！」"),
    ]
    
    for icon, title, time, desc, demo in signing:
        slide = prs.slides.add_slide(prs.slide_layouts[6])
        set_slide_bg_gradient(slide)
        
        idx = signing.index((icon, title, time, desc, demo)) + 1
        add_section_tag(slide, f"第六章 · 签约现场", Inches(0.8), Inches(0.5))
        add_title_shape(slide, title, Inches(0.8), Inches(1), Inches(11.733), Inches(0.8), Pt(28))
        
        time_box = slide.shapes.add_textbox(Inches(0.8), Inches(1.8), Inches(11.733), Inches(0.5))
        tf = time_box.text_frame
        p = tf.paragraphs[0]
        p.text = f"{icon} {time}"
        p.font.size = Pt(14)
        p.font.color.rgb = YOUJU_GREEN
        p.font.name = "Microsoft YaHei"
        
        desc_box = slide.shapes.add_textbox(Inches(0.8), Inches(2.4), Inches(11.733), Inches(2))
        tf = desc_box.text_frame
        tf.word_wrap = True
        p = tf.paragraphs[0]
        p.text = desc
        p.font.size = Pt(14)
        p.font.color.rgb = TEXT_DARK
        p.font.name = "Microsoft YaHei"
        p.line_spacing = 1.5
        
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
    
    # ===== 第17-19页：门店运营（3个场景） =====
    store_ops = [
        ("☀️", "场景13：晨会数据快速准备", "早上9:00",
         "以前：晨会前到处要数据，准备不充分\n\n现在：手机一查，晨会直接用",
         "店长：昨天各门店业绩怎么样？\nAI：昨日业绩汇总——\n青秀店：签单9单（二手房3+租赁5+新房1）\n西乡塘店：签单7单（二手房2+租赁4+新房1）\n江南店：签单5单（二手房1+租赁3+新房1）\n今日重点：跟进昨日带看未成交客户"),
        
        ("📊", "场景14：门店业绩实时追踪", "随时",
         "以前：想知道业绩得回店查系统\n\n现在：手机随时查，管理有数据",
         "店长：这个月各门店进度怎么样？\nAI：本月业绩进度（截至今日）：\n青秀店：目标50单，已完成38单（76%）\n西乡塘店：目标40单，已完成28单（70%）\n江南店：目标35单，已完成22单（63%）\n建议：江南店需加强带看转化"),
        
        ("🌙", "场景15：夕会总结自动生成", "晚上6:00",
         "以前：夕会前手动汇总一天工作，耗时耗力\n\n现在：AI自动汇总，直接汇报",
         "店长：帮我生成本店今日工作总结\nAI：青秀店今日工作总结——\n📊 签单：9单（二手房3+租赁5+新房1）\n👥 带看：18组，成交转化50%\n📞 新增客户：12个\n⚠️ 待跟进：昨日带看未成交客户6组\n💡 明日重点：跟进意向客户、约新带看"),
    ]
    
    for icon, title, time, desc, demo in store_ops:
        slide = prs.slides.add_slide(prs.slide_layouts[6])
        set_slide_bg_gradient(slide)
        
        idx = store_ops.index((icon, title, time, desc, demo)) + 1
        add_section_tag(slide, f"第七章 · 门店运营", Inches(0.8), Inches(0.5))
        add_title_shape(slide, title, Inches(0.8), Inches(1), Inches(11.733), Inches(0.8), Pt(28))
        
        time_box = slide.shapes.add_textbox(Inches(0.8), Inches(1.8), Inches(11.733), Inches(0.5))
        tf = time_box.text_frame
        p = tf.paragraphs[0]
        p.text = f"{icon} {time}"
        p.font.size = Pt(14)
        p.font.color.rgb = YOUJU_GREEN
        p.font.name = "Microsoft YaHei"
        
        desc_box = slide.shapes.add_textbox(Inches(0.8), Inches(2.4), Inches(11.733), Inches(2))
        tf = desc_box.text_frame
        tf.word_wrap = True
        p = tf.paragraphs[0]
        p.text = desc
        p.font.size = Pt(14)
        p.font.color.rgb = TEXT_DARK
        p.font.name = "Microsoft YaHei"
        p.line_spacing = 1.5
        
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
    
    # ===== 第20页：效率对比 =====
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_slide_bg_gradient(slide)
    add_section_tag(slide, "第八章 · 用数字说话", Inches(0.8), Inches(0.5))
    add_title_shape(slide, "线下作业效率对比", Inches(0.8), Inches(1), Inches(11.733), Inches(0.8), Pt(32))
    
    # 对比表格
    comparisons = [
        ("带看准备", "30分钟找资料", "3分钟AI生成", "90%"),
        ("现场答疑", "答不上来/回店查", "现场秒回", "95%"),
        ("价格谈判", "凭感觉降价", "有数据支撑", "80%"),
        ("材料准备", "漏带东西", "一次带齐", "100%"),
        ("跟进记录", "回店写30分钟", "现场生成10秒", "99%"),
        ("日报汇总", "手工1小时", "自动生成3分钟", "95%"),
        ("喜报制作", "回店15分钟", "现场10秒", "99%"),
    ]
    
    row_height = Inches(0.55)
    col_widths = [Inches(2), Inches(3.5), Inches(3.5), Inches(2)]
    start_y = Inches(2.2)
    
    headers = ["场景", "以前", "现在", "提效"]
    for col_idx, header in enumerate(headers):
        x = Inches(0.8) + sum(col_widths[:col_idx])
        w = col_widths[col_idx]
        
        cell = add_rounded_rect(slide, x, start_y, w - Pt(2), row_height - Pt(2), YOUJU_GREEN)
        text_box = slide.shapes.add_textbox(x + Pt(8), start_y + Pt(4), w - Pt(16), row_height - Pt(8))
        tf = text_box.text_frame
        p = tf.paragraphs[0]
        p.text = header
        p.font.size = Pt(11)
        p.font.bold = True
        p.font.color.rgb = WHITE
        p.font.name = "Microsoft YaHei"
    
    for row_idx, (scene, before, after, improve) in enumerate(comparisons):
        y = start_y + (row_idx + 1) * row_height
        x = Inches(0.8)
        
        for col_idx, cell_text in enumerate([scene, before, after, improve]):
            w = col_widths[col_idx]
            bg_color = WHITE if row_idx % 2 == 0 else LIGHT_GREEN
            text_color = TEXT_DARK
            
            cell = add_rounded_rect(slide, x, y, w - Pt(2), row_height - Pt(2), bg_color)
            text_box = slide.shapes.add_textbox(x + Pt(8), y + Pt(4), w - Pt(16), row_height - Pt(8))
            tf = text_box.text_frame
            tf.word_wrap = True
            p = tf.paragraphs[0]
            p.text = cell_text
            p.font.size = Pt(10)
            p.font.color.rgb = text_color
            p.font.name = "Microsoft YaHei"
            
            x += w
    
    summary = slide.shapes.add_textbox(Inches(0.8), Inches(6.5), Inches(11.733), Inches(0.6))
    tf = summary.text_frame
    p = tf.paragraphs[0]
    p.text = "AI让线下作业更高效：现场有数据、沟通有依据、记录不遗漏"
    p.font.size = Pt(14)
    p.font.bold = True
    p.font.color.rgb = YOUJU_GREEN
    p.font.name = "Microsoft YaHei"
    p.alignment = PP_ALIGN.CENTER
    
    # ===== 第21页：诚实清单 =====
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_slide_bg_gradient(slide)
    add_section_tag(slide, "第九章 · 诚实清单", Inches(0.8), Inches(0.5))
    add_title_shape(slide, "线下场景：能做 / 不能做 / 规划中", Inches(0.8), Inches(1), Inches(11.733), Inches(0.8), Pt(28))
    
    honest_sections = [
        ("✅ 已能线下使用", [
            "📊 现场数据查询（成交/竞品/政策）",
            "📋 客户信息现场录入",
            "✍️ 跟进记录现场生成",
            "🔍 材料清单现场查询",
            "🎨 成交喜报现场生成",
            "📊 晨会/夕会数据准备",
        ], RgbColor(0x22, 0xC5, 0x5E)),
        
        ("❌ 目前做不了", [
            "🏠 房源精准匹配（需房源系统）",
            "📞 客户自动跟进提醒（需CRM）",
            "🔄 带看路线自动规划（需地图API）",
            "📹 现场视频/图片识别",
        ], RgbColor(0xEF, 0x44, 0x44)),
        
        ("🔄 规划中", [
            "🏠 智能房源推荐（对接房源数据）",
            "📞 客户跟进自动提醒（对接CRM）",
            "📍 基于位置的周边推荐",
            "🤖 更多线下场景自动化",
        ], RgbColor(0x3B, 0x82, 0xF6)),
    ]
    
    for i, (title, items, color) in enumerate(honest_sections):
        left = Inches(0.8 + i * 4.2)
        top = Inches(2.3)
        width = Inches(3.9)
        height = Inches(3.8)
        
        bg = add_rounded_rect(slide, left, top, width, height, WHITE)
        
        title_box = slide.shapes.add_textbox(left + Pt(12), top + Pt(12), width - Pt(24), Pt(30))
        tf = title_box.text_frame
        p = tf.paragraphs[0]
        p.text = title
        p.font.size = Pt(16)
        p.font.bold = True
        p.font.color.rgb = color
        p.font.name = "Microsoft YaHei"
        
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
    
    quote = slide.shapes.add_textbox(Inches(0.8), Inches(6.3), Inches(11.733), Inches(0.6))
    tf = quote.text_frame
    p = tf.paragraphs[0]
    p.text = '"实事求是：能现场用的已经不少，做不到的也直说"'
    p.font.size = Pt(14)
    p.font.bold = True
    p.font.color.rgb = YOUJU_GREEN
    p.font.name = "Microsoft YaHei"
    p.alignment = PP_ALIGN.CENTER
    
    # ===== 第22页：如何开始 =====
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_slide_bg_gradient(slide)
    add_section_tag(slide, "第十章 · 落地", Inches(0.8), Inches(0.5))
    add_title_shape(slide, "线下作业如何用优居虾？", Inches(0.8), Inches(1), Inches(11.733), Inches(0.8), Pt(32))
    
    steps = [
        ("1", "带看前", "查数据、建客户档案、规划路线"),
        ("2", "带看中", "现场答疑、查竞品、记跟进"),
        ("3", "带看后", "自动生成跟进记录、更新客户状态"),
    ]
    
    for i, (num, title, desc) in enumerate(steps):
        left = Inches(1 + i * 4.2)
        top = Inches(2.5)
        
        add_card(slide, left, top, Inches(3.8), Inches(2.5), title, desc)
        
        num_box = slide.shapes.add_textbox(left + Inches(1.5), top - Inches(0.3), Inches(0.8), Inches(0.8))
        tf = num_box.text_frame
        p = tf.paragraphs[0]
        p.text = num
        p.font.size = Pt(48)
        p.font.bold = True
        p.font.color.rgb = YOUJU_GREEN
        p.font.name = "Microsoft YaHei"
        p.alignment = PP_ALIGN.CENTER
    
    tip_bg = add_rounded_rect(slide, Inches(0.8), Inches(5.3), Inches(11.733), Inches(1.5),
                               LIGHT_GREEN, YOUJU_GREEN)
    tip_box = slide.shapes.add_textbox(Inches(1), Inches(5.5), Inches(11.333), Inches(1.1))
    tf = tip_box.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = "💡 建议：从你最痛的线下场景开始——带看时答不上来？→ 先试现场数据查询。写跟进记录烦？→ 先试自动生成。用一个顺了，再扩展其他场景。"
    p.font.size = Pt(12)
    p.font.color.rgb = DARK_GREEN
    p.font.name = "Microsoft YaHei"
    p.line_spacing = 1.4
    
    # ===== 第23页：工作坊预热 =====
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_slide_bg_gradient(slide)
    add_section_tag(slide, "第十章 · 17:01 工作坊预热", Inches(0.8), Inches(0.5))
    add_title_shape(slide, "待会可以试的线下场景", Inches(0.8), Inches(1), Inches(11.733), Inches(0.8), Pt(32))
    
    workshop_items = [
        ("1", "📍 带看路线规划", "帮我规划一下今天带看的路线"),
        ("2", "📊 现场数据查询", "查一下这个小区最近成交数据"),
        ("3", "📋 客户信息录入", "帮我录入一个新客户的信息"),
        ("4", "✍️ 跟进记录生成", "帮我写一段带看后的跟进话术"),
    ]
    
    for i, (num, title, desc) in enumerate(workshop_items):
        left = Inches(1.5 + (i % 2) * 6)
        top = Inches(2.5 + (i // 2) * 2)
        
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
    
    tip = slide.shapes.add_textbox(Inches(0.8), Inches(6.3), Inches(11.733), Inches(0.6))
    tf = tip.text_frame
    p = tf.paragraphs[0]
    p.text = "💡 提示：带上你真实的带看/面谈场景来试！"
    p.font.size = Pt(14)
    p.font.bold = True
    p.font.color.rgb = YOUJU_GREEN
    p.font.name = "Microsoft YaHei"
    p.alignment = PP_ALIGN.CENTER
    
    # ===== 第24页：Q&A =====
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_slide_bg_gradient(slide)
    add_section_tag(slide, "第十章 · 互动体验", Inches(0.8), Inches(0.5))
    add_title_shape(slide, "Q&A + 现场体验", Inches(0.8), Inches(1), Inches(11.733), Inches(0.8), Pt(36))
    
    icon = slide.shapes.add_textbox(Inches(5.5), Inches(2), Inches(2), Inches(1))
    tf = icon.text_frame
    p = tf.paragraphs[0]
    p.text = "💬"
    p.font.size = Pt(72)
    p.alignment = PP_ALIGN.CENTER
    
    sub = slide.shapes.add_textbox(Inches(0.8), Inches(3.2), Inches(11.733), Inches(0.6))
    tf = sub.text_frame
    p = tf.paragraphs[0]
    p.text = "现在，轮到你提问了"
    p.font.size = Pt(28)
    p.font.bold = True
    p.font.color.rgb = TEXT_DARK
    p.font.name = "Microsoft YaHei"
    p.alignment = PP_ALIGN.CENTER
    
    qa_options = [
        ("❓", "开放提问", "关于线下作业提效的任何问题"),
        ("🎯", "现场演示", "当场出题，AI实时回答"),
        ("📱", "打开企微体验", "现在就试试线下场景"),
    ]
    
    for i, (icon, title, desc) in enumerate(qa_options):
        left = Inches(1 + i * 4.2)
        top = Inches(4.2)
        add_card(slide, left, top, Inches(3.8), Inches(1.8), title, desc, icon)
    
    # ===== 第25页：致谢 =====
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_slide_bg_gradient(slide)
    
    icon = slide.shapes.add_textbox(Inches(5.5), Inches(1.5), Inches(2), Inches(1))
    tf = icon.text_frame
    p = tf.paragraphs[0]
    p.text = "🦐"
    p.font.size = Pt(64)
    p.alignment = PP_ALIGN.CENTER
    
    title = slide.shapes.add_textbox(Inches(0.8), Inches(2.8), Inches(11.733), Inches(0.8))
    tf = title.text_frame
    p = tf.paragraphs[0]
    p.text = "感谢聆听"
    p.font.size = Pt(44)
    p.font.bold = True
    p.font.color.rgb = YOUJU_GREEN
    p.font.name = "Microsoft YaHei"
    p.alignment = PP_ALIGN.CENTER
    
    sub = slide.shapes.add_textbox(Inches(0.8), Inches(3.8), Inches(11.733), Inches(0.5))
    tf = sub.text_frame
    p = tf.paragraphs[0]
    p.text = "AI让线下作业更高效"
    p.font.size = Pt(24)
    p.font.color.rgb = TEXT_GRAY
    p.font.name = "Microsoft YaHei"
    p.alignment = PP_ALIGN.CENTER
    
    quote = slide.shapes.add_textbox(Inches(0.8), Inches(4.5), Inches(11.733), Inches(0.6))
    tf = quote.text_frame
    p = tf.paragraphs[0]
    p.text = '"今天不用，明天就被用了AI的人超越。"'
    p.font.size = Pt(18)
    p.font.color.rgb = DARK_GREEN
    p.font.name = "Microsoft YaHei"
    p.alignment = PP_ALIGN.CENTER
    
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
    output_path = "/root/.openclaw/workspace/presentation/优居虾_AI赋能线下业务提效.pptx"
    prs.save(output_path)
    print(f"PPT已生成: {output_path}")
    print(f"总页数: {len(prs.slides)}")
    
    return output_path

if __name__ == "__main__":
    create_presentation()
