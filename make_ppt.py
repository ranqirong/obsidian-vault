#!/usr/bin/env python3
"""优居虾PPT - 面向房产中介同行的AI效率革命"""

from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE
import os

# 优居品牌色
GREEN = RGBColor(0x00, 0xA6, 0x51)
DARK_GREEN = RGBColor(0x00, 0x8C, 0x44)
LIGHT_GREEN = RGBColor(0xE6, 0xF7, 0xED)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
DARK_GRAY = RGBColor(0x33, 0x33, 0x33)
MID_GRAY = RGBColor(0x66, 0x66, 0x66)
LIGHT_GRAY = RGBColor(0xF5, 0xF5, 0xF5)
ACCENT = RGBColor(0x00, 0x6D, 0x35)

prs = Presentation()
prs.slide_width = Inches(13.333)
prs.slide_height = Inches(7.5)

SLIDE_W = prs.slide_width
SLIDE_H = prs.slide_height

def add_bg(slide, color=WHITE):
    """纯色背景"""
    bg = slide.background
    fill = bg.fill
    fill.solid()
    fill.fore_color.rgb = color

def add_gradient_bg(slide):
    """模拟渐变背景 - 用绿色底+浅色矩形"""
    add_bg(slide, GREEN)
    # 右上角装饰圆
    shape = slide.shapes.add_shape(MSO_SHAPE.OVAL, Inches(10), Inches(-2), Inches(6), Inches(6))
    shape.fill.solid()
    shape.fill.fore_color.rgb = DARK_GREEN
    shape.line.fill.background()

def add_rect(slide, left, top, width, height, fill_color, line_color=None):
    s = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, left, top, width, height)
    s.fill.solid()
    s.fill.fore_color.rgb = fill_color
    if line_color:
        s.line.color.rgb = line_color
        s.line.width = Pt(1)
    else:
        s.line.fill.background()
    return s

def add_rounded_rect(slide, left, top, width, height, fill_color):
    s = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, left, top, width, height)
    s.fill.solid()
    s.fill.fore_color.rgb = fill_color
    s.line.fill.background()
    return s

def add_text_box(slide, left, top, width, height, text, font_size=18, bold=False,
                 color=DARK_GRAY, alignment=PP_ALIGN.LEFT, font_name='Microsoft YaHei'):
    txBox = slide.shapes.add_textbox(left, top, width, height)
    tf = txBox.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = text
    p.font.size = Pt(font_size)
    p.font.bold = bold
    p.font.color.rgb = color
    p.font.name = font_name
    p.alignment = alignment
    return txBox

def add_para(tf, text, font_size=16, bold=False, color=DARK_GRAY,
             alignment=PP_ALIGN.LEFT, space_before=Pt(6), font_name='Microsoft YaHei'):
    p = tf.add_paragraph()
    p.text = text
    p.font.size = Pt(font_size)
    p.font.bold = bold
    p.font.color.rgb = color
    p.font.name = font_name
    p.alignment = alignment
    if space_before:
        p.space_before = space_before
    return p

def add_top_bar(slide):
    """绿色顶部栏"""
    add_rect(slide, Emu(0), Emu(0), SLIDE_W, Inches(0.08), GREEN)

def add_slide_number(slide, num, total=14):
    add_text_box(slide, Inches(12.5), Inches(7.05), Inches(0.7), Inches(0.35),
                 f"{num}/{total}", 9, False, MID_GRAY, PP_ALIGN.RIGHT)

def add_footer_line(slide):
    """底部装饰线"""
    add_rect(slide, Inches(0.5), Inches(7.1), Inches(12.333), Pt(1), GREEN)
    add_text_box(slide, Inches(0.5), Inches(7.15), Inches(5), Inches(0.3),
                 "优居虾 · AI赋能房产中介", 8, False, MID_GRAY, font_name='Microsoft YaHei')


# ==================== SLIDE 1: 封面 ====================
slide = prs.slides.add_slide(prs.slide_layouts[6])  # blank
add_bg(slide, WHITE)

# 左侧大色块
add_rect(slide, Emu(0), Emu(0), Inches(5.5), SLIDE_H, GREEN)

# 左上角logo区域
add_text_box(slide, Inches(0.6), Inches(0.5), Inches(3), Inches(0.5),
             "优居效率改革部出品", 12, True, WHITE, font_name='Microsoft YaHei')

# 主标题
add_text_box(slide, Inches(0.6), Inches(2.5), Inches(4.5), Inches(1.2),
             "优居虾", 56, True, WHITE, font_name='Microsoft YaHei')

# 副标题
add_text_box(slide, Inches(0.6), Inches(3.8), Inches(4.5), Inches(0.8),
             "AI时代，房产中介的效率革命", 22, False, LIGHT_GREEN, font_name='Microsoft YaHei')

# 右侧信息
add_text_box(slide, Inches(6.5), Inches(2.5), Inches(6), Inches(0.6),
             "当一个AI住进了公司", 28, True, GREEN, font_name='Microsoft YaHei')

add_text_box(slide, Inches(6.5), Inches(3.3), Inches(6), Inches(0.5),
             "—— 优居虾实战分享", 18, False, MID_GRAY, font_name='Microsoft YaHei')

# 装饰线条
add_rect(slide, Inches(6.5), Inches(4.0), Inches(3), Pt(3), GREEN)

# 底部信息
add_text_box(slide, Inches(6.5), Inches(4.5), Inches(6), Inches(0.4),
             "面向：房产中介同行", 14, False, MID_GRAY, font_name='Microsoft YaHei')
add_text_box(slide, Inches(6.5), Inches(5.0), Inches(6), Inches(0.4),
             "时长：60分钟", 14, False, MID_GRAY, font_name='Microsoft YaHei')

# 右侧装饰大圆
shape = slide.shapes.add_shape(MSO_SHAPE.OVAL, Inches(9.5), Inches(4.8), Inches(3.5), Inches(3.5))
shape.fill.solid()
shape.fill.fore_color.rgb = LIGHT_GREEN
shape.line.fill.background()
shape.text_frame.paragraphs[0].text = "🦐"
shape.text_frame.paragraphs[0].font.size = Pt(80)
shape.text_frame.paragraphs[0].alignment = PP_ALIGN.CENTER
shape.text_frame.paragraphs[0].font.name = 'Microsoft YaHei'

add_slide_number(slide, 1)


# ==================== SLIDE 2: 目录 ====================
slide = prs.slides.add_slide(prs.slide_layouts[6])
add_bg(slide, WHITE)
add_top_bar(slide)
add_footer_line(slide)

add_text_box(slide, Inches(0.6), Inches(0.3), Inches(5), Inches(0.6),
             "目 录", 36, True, GREEN, font_name='Microsoft YaHei')

add_rect(slide, Inches(0.6), Inches(1.0), Inches(3), Pt(3), GREEN)

parts = [
    ("01", "认识优居虾", "我是谁 / 我从哪来 / 我和别人的区别", "10分钟"),
    ("02", "优居虾能做什么？", "核心能力全景图 + 现场演示", "20分钟"),
    ("03", "优居虾 vs WorkBuddy", "同类产品横向对比", "10分钟"),
    ("04", "AI给中小中介带来的价值", "痛点分析 / 解决方案 / 投入产出比", "15分钟"),
    ("05", "互动体验 + Q&A", "现场体验 & 交流答疑", "5分钟"),
]

for i, (num, title, desc, time) in enumerate(parts):
    y = Inches(1.5) + Inches(i * 1.15)
    # 编号
    add_rounded_rect(slide, Inches(0.8), y, Inches(0.7), Inches(0.7), GREEN)
    add_text_box(slide, Inches(0.8), y + Inches(0.12), Inches(0.7), Inches(0.5),
                 num, 22, True, WHITE, PP_ALIGN.CENTER, font_name='Microsoft YaHei')
    # 标题+描述
    add_text_box(slide, Inches(1.8), y + Inches(0.05), Inches(8), Inches(0.4),
                 title, 18, True, DARK_GRAY, font_name='Microsoft YaHei')
    add_text_box(slide, Inches(1.8), y + Inches(0.42), Inches(8), Inches(0.3),
                 desc, 12, False, MID_GRAY, font_name='Microsoft YaHei')
    # 时长
    add_text_box(slide, Inches(10.5), y + Inches(0.15), Inches(2), Inches(0.4),
                 time, 14, True, GREEN, PP_ALIGN.RIGHT, font_name='Microsoft YaHei')

add_slide_number(slide, 2)


# ==================== SLIDE 3: 我是谁？ ====================
slide = prs.slides.add_slide(prs.slide_layouts[6])
add_bg(slide, WHITE)
add_top_bar(slide)
add_footer_line(slide)

add_text_box(slide, Inches(0.6), Inches(0.2), Inches(8), Inches(0.6),
             "01  认识优居虾", 28, True, GREEN, font_name='Microsoft YaHei')
add_rect(slide, Inches(0.6), Inches(0.9), Inches(3), Pt(3), GREEN)

# 标题
add_text_box(slide, Inches(1.5), Inches(1.2), Inches(10), Inches(0.6),
             "我是谁？", 32, True, DARK_GRAY, font_name='Microsoft YaHei')

# 三个卡片
cards = [
    ("🤖", "AI 智能体", "优居自研的数字员工\n不是APP，不是软件\n是一个「住在企业微信里的同事」"),
    ("💬", "零门槛交互", "不用下载、不用登录\n打开企业微信就能对话\n就像跟同事聊天一样简单"),
    ("⏰", "7×24 在线", "永不休息、随时响应\n半夜也能帮你查数据\n随叫随到，从不请假"),
]

for i, (icon, title, desc) in enumerate(cards):
    x = Inches(1.2) + Inches(i * 3.8)
    y = Inches(2.2)
    card = add_rounded_rect(slide, x, y, Inches(3.4), Inches(3.5), LIGHT_GREEN)
    card.shadow.inherit = False
    
    # 图标
    tb = add_text_box(slide, x + Inches(1.2), y + Inches(0.2), Inches(1), Inches(0.8),
                      icon, 40, False, GREEN, PP_ALIGN.CENTER, font_name='Microsoft YaHei')
    
    # 标题
    add_text_box(slide, x + Inches(0.3), y + Inches(1.2), Inches(2.8), Inches(0.4),
                 title, 18, True, GREEN, PP_ALIGN.CENTER, font_name='Microsoft YaHei')
    
    # 描述
    desc_tb = add_text_box(slide, x + Inches(0.3), y + Inches(1.8), Inches(2.8), Inches(1.5),
                           "", 13, False, DARK_GRAY, PP_ALIGN.CENTER, font_name='Microsoft YaHei')
    tf = desc_tb.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = desc
    p.font.size = Pt(13)
    p.font.color.rgb = DARK_GRAY
    p.font.name = 'Microsoft YaHei'
    p.alignment = PP_ALIGN.CENTER
    # 需要手动换行
    lines = desc.split('\n')
    p.text = lines[0]
    for line in lines[1:]:
        add_para(tf, line, 13, False, DARK_GRAY, PP_ALIGN.CENTER, Pt(8))

add_slide_number(slide, 3)


# ==================== SLIDE 4: 我从哪来？ ====================
slide = prs.slides.add_slide(prs.slide_layouts[6])
add_bg(slide, WHITE)
add_top_bar(slide)
add_footer_line(slide)

add_text_box(slide, Inches(0.6), Inches(0.2), Inches(8), Inches(0.6),
             "01  认识优居虾", 28, True, GREEN, font_name='Microsoft YaHei')
add_rect(slide, Inches(0.6), Inches(0.9), Inches(3), Pt(3), GREEN)

add_text_box(slide, Inches(1.5), Inches(1.2), Inches(10), Inches(0.6),
             "我从哪里来？", 32, True, DARK_GRAY, font_name='Microsoft YaHei')

add_text_box(slide, Inches(1.5), Inches(1.9), Inches(10), Inches(0.4),
             "优居效率改革部出品 — 从数据助手到全能数字员工的进化之路", 14, False, MID_GRAY, font_name='Microsoft YaHei')

# 时间轴
timeline = [
    ("v0.1", "数据助手", "MCP工具接入\n数据查询导出"),
    ("v0.2", "多技能Agent", "技能体系构建\n文档/表格/消息"),
    ("v0.3", "自动化任务", "定时任务/定时推送\n主动巡检告警"),
    ("v1.0", "全能数字员工", "完整业务能力\n记忆/自主学习"),
]

bar_y = Inches(3.5)
bar_h = Inches(0.15)
add_rect(slide, Inches(1.5), bar_y + Inches(0.3), Inches(10), bar_h, GREEN)

for i, (ver, title, desc) in enumerate(timeline):
    x = Inches(1.5) + Inches(i * 2.8)
    # 圆点
    shape = slide.shapes.add_shape(MSO_SHAPE.OVAL, x + Inches(1.05), bar_y + Inches(0.15),
                                    Inches(0.5), Inches(0.5))
    shape.fill.solid()
    shape.fill.fore_color.rgb = GREEN if i < 3 else DARK_GREEN
    shape.line.fill.background()
    tf = shape.text_frame
    tf.paragraphs[0].text = ver
    tf.paragraphs[0].font.size = Pt(11)
    tf.paragraphs[0].font.bold = True
    tf.paragraphs[0].font.color.rgb = WHITE
    tf.paragraphs[0].font.name = 'Microsoft YaHei'
    tf.paragraphs[0].alignment = PP_ALIGN.CENTER
    
    # 标题
    add_text_box(slide, x + Inches(0.1), bar_y + Inches(0.85), Inches(2.2), Inches(0.4),
                 title, 16, True, DARK_GRAY, PP_ALIGN.CENTER, font_name='Microsoft YaHei')
    
    # 描述
    desc_tb = add_text_box(slide, x + Inches(0.1), bar_y + Inches(1.25), Inches(2.2), Inches(1.2),
                           "", 12, False, MID_GRAY, PP_ALIGN.CENTER, font_name='Microsoft YaHei')
    tf2 = desc_tb.text_frame
    tf2.word_wrap = True
    lines = desc.split('\n')
    p = tf2.paragraphs[0]
    p.text = lines[0]
    p.font.size = Pt(12)
    p.font.color.rgb = MID_GRAY
    p.font.name = 'Microsoft YaHei'
    p.alignment = PP_ALIGN.CENTER
    for line in lines[1:]:
        add_para(tf2, line, 12, False, MID_GRAY, PP_ALIGN.CENTER, Pt(4))

# 底部金句
quote = add_rounded_rect(slide, Inches(2), Inches(5.8), Inches(9.333), Inches(0.8), GREEN)
add_text_box(slide, Inches(2.5), Inches(5.9), Inches(8.5), Inches(0.6),
             "\" 不是未来已来，是优居AI正在发生 \"", 18, True, WHITE, PP_ALIGN.CENTER, font_name='Microsoft YaHei')

add_slide_number(slide, 4)


# ==================== SLIDE 5: 核心能力全景图 ====================
slide = prs.slides.add_slide(prs.slide_layouts[6])
add_bg(slide, WHITE)
add_top_bar(slide)
add_footer_line(slide)

add_text_box(slide, Inches(0.6), Inches(0.2), Inches(8), Inches(0.6),
             "02  优居虾能做什么？", 28, True, GREEN, font_name='Microsoft YaHei')
add_rect(slide, Inches(0.6), Inches(0.9), Inches(3), Pt(3), GREEN)

add_text_box(slide, Inches(1.5), Inches(1.1), Inches(10), Inches(0.6),
             "核心能力全景图", 32, True, DARK_GRAY, font_name='Microsoft YaHei')

# 7个能力卡片 2行
capabilities = [
    ("📊", "数据查询\n与报表", "流量/签单/带看\n转化率/佣金明细\n一句话导出报表"),
    ("📋", "智能表格\n管理", "自动创建表格\n写入数据生成视图\n跨系统数据整合"),
    ("📄", "文档处理", "读取PDF/PPT/Word\n提取关键信息\n自动生成摘要"),
    ("🗓️", "日程与\n会议管理", "创建会议/查日程\n管理待办事项\n团队协同安排"),
    ("📢", "消息推送", "定时推送日报\n数据异常告警\n自动巡检通知"),
    ("🤖", "自动化任务", "定时执行脚本\n主动巡检提醒\n7×24自动运行"),
    ("🌐", "网页搜索\n与分析", "竞品数据查询\n政策市场分析\n信息汇总提炼"),
]

for i, (icon, title, desc) in enumerate(capabilities):
    col = i % 4
    row = i // 4
    x = Inches(0.8) + Inches(col * 3.1)
    y = Inches(1.9) + Inches(row * 2.8)
    
    card = add_rounded_rect(slide, x, y, Inches(2.8), Inches(2.5), LIGHT_GREEN)
    
    add_text_box(slide, x + Inches(0.2), y + Inches(0.1), Inches(0.6), Inches(0.5),
                 icon, 28, False, GREEN, font_name='Microsoft YaHei')
    
    add_text_box(slide, x + Inches(0.2), y + Inches(0.65), Inches(2.4), Inches(0.6),
                 title, 15, True, GREEN, font_name='Microsoft YaHei')
    
    desc_tb = add_text_box(slide, x + Inches(0.2), y + Inches(1.3), Inches(2.4), Inches(1.1),
                           "", 11, False, MID_GRAY, font_name='Microsoft YaHei')
    tf = desc_tb.text_frame
    tf.word_wrap = True
    lines = desc.split('\n')
    p = tf.paragraphs[0]
    p.text = lines[0]
    p.font.size = Pt(11)
    p.font.color.rgb = MID_GRAY
    p.font.name = 'Microsoft YaHei'
    for line in lines[1:]:
        add_para(tf, line, 11, False, MID_GRAY, PP_ALIGN.LEFT, Pt(3))

add_slide_number(slide, 5)


# ==================== SLIDE 6: vs WorkBuddy 对比 ====================
slide = prs.slides.add_slide(prs.slide_layouts[6])
add_bg(slide, WHITE)
add_top_bar(slide)
add_footer_line(slide)

add_text_box(slide, Inches(0.6), Inches(0.2), Inches(8), Inches(0.6),
             "03  优居虾 vs WorkBuddy", 28, True, GREEN, font_name='Microsoft YaHei')
add_rect(slide, Inches(0.6), Inches(0.9), Inches(3), Pt(3), GREEN)

add_text_box(slide, Inches(1.5), Inches(1.1), Inches(10), Inches(0.6),
             "不是工具之争，是「同事」与「工具」的区别", 24, True, DARK_GRAY, font_name='Microsoft YaHei')

# 对比表格 - 手动绘制
headers = ["对比维度", "🦐 优居虾", "WorkBuddy"]
cols_w = [Inches(2.5), Inches(5.5), Inches(5.5)]
rows_data = [
    ["交互方式", "企业微信直接对话，零门槛", "需要单独客户端/平台"],
    ["部署成本", "零部署，开箱即用", "需配置环境、安装依赖"],
    ["业务能力", "深度对接房产中介业务系统", "通用文档处理为主"],
    ["自动化", "定时任务、主动推送、自动巡检", "被动响应为主"],
    ["数据权限", "内置企微权限体系，安全可控", "需额外配置权限"],
    ["迭代速度", "40天10次迭代，按需定制", "标准化产品，定制周期长"],
    ["记忆能力", "长期记忆，越用越懂你", "每次对话独立，不记忆"],
]

# 表头
for j, (h, w) in enumerate(zip(headers, cols_w)):
    x = Inches(0.8)
    if j > 0:
        x = Inches(0.8) + sum(cols_w[k] for k in range(j))
    cell = add_rect(slide, x, Inches(2.0), w, Inches(0.5), GREEN)
    tb = add_text_box(slide, x + Inches(0.15), Inches(2.05), w - Inches(0.3), Inches(0.4),
                      h, 14, True, WHITE, PP_ALIGN.CENTER, font_name='Microsoft YaHei')

# 表格数据
for i, row in enumerate(rows_data):
    y = Inches(2.5) + Inches(i * 0.55)
    bg_color = LIGHT_GREEN if i % 2 == 0 else WHITE
    for j, (val, w) in enumerate(zip(row, cols_w)):
        x = Inches(0.8)
        if j > 0:
            x = Inches(0.8) + sum(cols_w[k] for k in range(j))
        cell = add_rect(slide, x, y, w, Inches(0.55), bg_color, RGBColor(0xE0, 0xE0, 0xE0))
        bold = (j == 0)
        fc = DARK_GRAY if j == 0 else (GREEN if j == 1 else MID_GRAY)
        align = PP_ALIGN.LEFT if j == 0 else PP_ALIGN.CENTER
        add_text_box(slide, x + Inches(0.15), y + Inches(0.08), w - Inches(0.3), Inches(0.4),
                     val, 12, bold, fc, align, font_name='Microsoft YaHei')

# 底部总结
quote = add_rounded_rect(slide, Inches(2), Inches(6.4), Inches(9.333), Inches(0.6), GREEN)
add_text_box(slide, Inches(2.5), Inches(6.45), Inches(8.5), Inches(0.5),
             "\" WorkBuddy是好工具，优居虾是懂你业务的数字同事 \"", 16, True, WHITE, PP_ALIGN.CENTER, font_name='Microsoft YaHei')

add_slide_number(slide, 6)


# ==================== SLIDE 7: 中小中介的痛点 ====================
slide = prs.slides.add_slide(prs.slide_layouts[6])
add_bg(slide, WHITE)
add_top_bar(slide)
add_footer_line(slide)

add_text_box(slide, Inches(0.6), Inches(0.2), Inches(8), Inches(0.6),
             "04  AI给中小中介带来的价值", 28, True, GREEN, font_name='Microsoft YaHei')
add_rect(slide, Inches(0.6), Inches(0.9), Inches(3), Pt(3), GREEN)

add_text_box(slide, Inches(1.5), Inches(1.1), Inches(10), Inches(0.6),
             "中小房产中介的典型痛点", 32, True, DARK_GRAY, font_name='Microsoft YaHei')

pain_points = [
    ("❌", "没有专职数据分析岗", "报表全靠人工Excel，每天花1-2小时拉数据"),
    ("❌", "信息分散在各系统", "找数据像大海捞针，跨平台查询效率极低"),
    ("❌", "管理粗放", "缺乏数据驱动的决策能力，靠感觉拍脑袋"),
    ("❌", "培训成本高", "新人上手慢，老员工带新人占用大量时间"),
    ("❌", "重复劳动多", "日报、周报、巡检全靠人工，容易遗漏"),
]

for i, (icon, title, desc) in enumerate(pain_points):
    y = Inches(2.0) + Inches(i * 0.9)
    
    add_text_box(slide, Inches(1.5), y, Inches(0.5), Inches(0.4),
                 icon, 20, False, DARK_GRAY, font_name='Microsoft YaHei')
    
    add_text_box(slide, Inches(2.2), y, Inches(4), Inches(0.4),
                 title, 16, True, DARK_GRAY, font_name='Microsoft YaHei')
    
    add_text_box(slide, Inches(2.2), y + Inches(0.35), Inches(9), Inches(0.35),
                 desc, 13, False, MID_GRAY, font_name='Microsoft YaHei')
    
    add_rect(slide, Inches(2.2), y + Inches(0.75), Inches(9), Pt(0.5), LIGHT_GREEN)

add_slide_number(slide, 7)


# ==================== SLIDE 8: 解决方案 ====================
slide = prs.slides.add_slide(prs.slide_layouts[6])
add_bg(slide, WHITE)
add_top_bar(slide)
add_footer_line(slide)

add_text_box(slide, Inches(0.6), Inches(0.2), Inches(8), Inches(0.6),
             "04  AI给中小中介带来的价值", 28, True, GREEN, font_name='Microsoft YaHei')
add_rect(slide, Inches(0.6), Inches(0.9), Inches(3), Pt(3), GREEN)

add_text_box(slide, Inches(1.5), Inches(1.1), Inches(10), Inches(0.6),
             "优居虾的解决方案", 32, True, DARK_GRAY, font_name='Microsoft YaHei')

solutions = [
    ("✅", "人人都是数据分析师", "用自然语言查数据，不用学SQL\n一句「帮我导出本月签单数据」就能搞定"),
    ("✅", "7×24小时数字员工", "一个AI顶半个运营团队\n自动处理日报、巡检、数据推送"),
    ("✅", "数据驱动决策", "随时看经营指标，不靠感觉\n转化率、带看量、签单量一目了然"),
    ("✅", "降低培训成本", "新人问AI比问老员工还快\n业务知识随时可查可问"),
    ("✅", "自动化释放人力", "重复工作交给AI\n人做更有价值的事"),
]

for i, (icon, title, desc) in enumerate(solutions):
    x = Inches(0.8) + Inches((i % 3) * 4.2)
    y = Inches(2.0) + Inches((i // 3) * 2.8)
    
    card = add_rounded_rect(slide, x, y, Inches(3.8), Inches(2.5), LIGHT_GREEN)
    
    add_text_box(slide, x + Inches(0.2), y + Inches(0.15), Inches(0.5), Inches(0.4),
                 icon, 20, False, GREEN, font_name='Microsoft YaHei')
    
    add_text_box(slide, x + Inches(0.7), y + Inches(0.15), Inches(2.9), Inches(0.4),
                 title, 16, True, GREEN, font_name='Microsoft YaHei')
    
    desc_tb = add_text_box(slide, x + Inches(0.2), y + Inches(0.7), Inches(3.4), Inches(1.5),
                           "", 12, False, DARK_GRAY, font_name='Microsoft YaHei')
    tf = desc_tb.text_frame
    tf.word_wrap = True
    lines = desc.split('\n')
    p = tf.paragraphs[0]
    p.text = lines[0]
    p.font.size = Pt(12)
    p.font.color.rgb = DARK_GRAY
    p.font.name = 'Microsoft YaHei'
    for line in lines[1:]:
        add_para(tf, line, 12, False, DARK_GRAY, PP_ALIGN.LEFT, Pt(6))

add_slide_number(slide, 8)


# ==================== SLIDE 9: 投入产出比 ====================
slide = prs.slides.add_slide(prs.slide_layouts[6])
add_bg(slide, WHITE)
add_top_bar(slide)
add_footer_line(slide)

add_text_box(slide, Inches(0.6), Inches(0.2), Inches(8), Inches(0.6),
             "04  AI给中小中介带来的价值", 28, True, GREEN, font_name='Microsoft YaHei')
add_rect(slide, Inches(0.6), Inches(0.9), Inches(3), Pt(3), GREEN)

add_text_box(slide, Inches(1.5), Inches(1.1), Inches(10), Inches(0.6),
             "投入产出比 — 算一笔经济账", 32, True, DARK_GRAY, font_name='Microsoft YaHei')

# 左边：传统方式
add_rounded_rect(slide, Inches(1.2), Inches(2.0), Inches(5), Inches(3.5), RGBColor(0xFF, 0xF0, 0xF0))
add_text_box(slide, Inches(1.5), Inches(2.2), Inches(4.5), Inches(0.4),
             "传统方式", 22, True, RGBColor(0xCC, 0x33, 0x33), font_name='Microsoft YaHei')
add_rect(slide, Inches(1.5), Inches(2.65), Inches(2), Pt(2), RGBColor(0xCC, 0x33, 0x33))

items_left = [
    "招1个数据运营：月薪 8,000+",
    "手动做报表：每天 1-2 小时",
    "新人培训：老员工占用大量时间",
    "重复劳动：日报/周报/巡检人工完成",
    "决策靠感觉：缺乏实时数据支撑",
]
for i, item in enumerate(items_left):
    add_text_box(slide, Inches(1.5), Inches(2.9) + Inches(i * 0.45), Inches(4.5), Inches(0.4),
                 "• " + item, 13, False, DARK_GRAY, font_name='Microsoft YaHei')

# 右边：优居虾方式
add_rounded_rect(slide, Inches(7.2), Inches(2.0), Inches(5), Inches(3.5), LIGHT_GREEN)
add_text_box(slide, Inches(7.5), Inches(2.2), Inches(4.5), Inches(0.4),
             "优居虾方式", 22, True, GREEN, font_name='Microsoft YaHei')
add_rect(slide, Inches(7.5), Inches(2.65), Inches(2), Pt(2), GREEN)

items_right = [
    "零额外人力成本，即开即用",
    "数据查询：秒级出结果",
    "新人问AI：随时可查可问",
    "自动化：日报/周报/巡检全自动",
    "数据驱动决策：实时指标看板",
]
for i, item in enumerate(items_right):
    add_text_box(slide, Inches(7.5), Inches(2.9) + Inches(i * 0.45), Inches(4.5), Inches(0.4),
                 "✓ " + item, 13, False, DARK_GRAY, font_name='Microsoft YaHei')

# 底部总结
add_text_box(slide, Inches(2), Inches(5.8), Inches(9.333), Inches(0.5),
             "效率提升：数据查询 小时级 → 秒级 ｜ 报表制作 天级 → 分钟级", 16, True, GREEN, PP_ALIGN.CENTER, font_name='Microsoft YaHei')

add_slide_number(slide, 9)


# ==================== SLIDE 10: 演示场景 ====================
slide = prs.slides.add_slide(prs.slide_layouts[6])
add_bg(slide, WHITE)
add_top_bar(slide)
add_footer_line(slide)

add_text_box(slide, Inches(0.6), Inches(0.2), Inches(8), Inches(0.6),
             "02  现场演示", 28, True, GREEN, font_name='Microsoft YaHei')
add_rect(slide, Inches(0.6), Inches(0.9), Inches(3), Pt(3), GREEN)

add_text_box(slide, Inches(1.5), Inches(1.1), Inches(10), Inches(0.6),
             "看优居虾如何实战", 32, True, DARK_GRAY, font_name='Microsoft YaHei')

demos = [
    ("演示一", "📊 一句话导出报表", "「帮我导出本月签单数据」", "无需写SQL、无需拉表格\n优居虾直接生成Excel报表\n包含：签单量/带看量/转化率"),
    ("演示二", "📢 自动生成团队日报", "「给我看看今天的团队日报」", "自动汇总各城市数据\n生成结构化日报内容\n一键推送到管理群"),
    ("演示三", "📋 智能表格管理", "「帮我创建一个房源跟进表」", "自动创建智能表格\n设置字段和视图\n写入初始数据模板"),
]

for i, (label, title, command, desc) in enumerate(demos):
    y = Inches(2.0) + Inches(i * 1.7)
    
    # 序号标签
    add_rounded_rect(slide, Inches(1.2), y + Inches(0.1), Inches(1.2), Inches(0.35), GREEN)
    add_text_box(slide, Inches(1.2), y + Inches(0.12), Inches(1.2), Inches(0.3),
                 label, 12, True, WHITE, PP_ALIGN.CENTER, font_name='Microsoft YaHei')
    
    # 标题
    add_text_box(slide, Inches(2.6), y + Inches(0.05), Inches(4), Inches(0.4),
                 title, 18, True, DARK_GRAY, font_name='Microsoft YaHei')
    
    # 命令
    add_text_box(slide, Inches(2.6), y + Inches(0.45), Inches(4), Inches(0.35),
                 command, 12, False, GREEN, font_name='Microsoft YaHei')
    
    # 描述卡片
    desc_card = add_rounded_rect(slide, Inches(7), y, Inches(5), Inches(1.3), LIGHT_GREEN)
    desc_tb = add_text_box(slide, Inches(7.2), y + Inches(0.1), Inches(4.6), Inches(1.1),
                           "", 12, False, DARK_GRAY, font_name='Microsoft YaHei')
    tf = desc_tb.text_frame
    tf.word_wrap = True
    lines = desc.split('\n')
    p = tf.paragraphs[0]
    p.text = lines[0]
    p.font.size = Pt(12)
    p.font.color.rgb = DARK_GRAY
    p.font.name = 'Microsoft YaHei'
    for line in lines[1:]:
        add_para(tf, line, 12, False, DARK_GRAY, PP_ALIGN.LEFT, Pt(4))

add_slide_number(slide, 10)


# ==================== SLIDE 11: 互动体验 ====================
slide = prs.slides.add_slide(prs.slide_layouts[6])
add_bg(slide, WHITE)
add_top_bar(slide)
add_footer_line(slide)

add_text_box(slide, Inches(0.6), Inches(0.2), Inches(8), Inches(0.6),
             "05  互动体验 + Q&A", 28, True, GREEN, font_name='Microsoft YaHei')
add_rect(slide, Inches(0.6), Inches(0.9), Inches(3), Pt(3), GREEN)

add_text_box(slide, Inches(1.5), Inches(1.2), Inches(10), Inches(0.6),
             "现在，轮到你来试试！", 32, True, DARK_GRAY, font_name='Microsoft YaHei')

# 中间大手机图标
shape = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(5), Inches(2.2), Inches(3.333), Inches(3.5))
shape.fill.solid()
shape.fill.fore_color.rgb = LIGHT_GREEN
shape.line.color.rgb = GREEN
shape.line.width = Pt(3)

tf = shape.text_frame
tf.word_wrap = True
p = tf.paragraphs[0]
p.text = "📱"
p.font.size = Pt(60)
p.font.name = 'Microsoft YaHei'
p.alignment = PP_ALIGN.CENTER
add_para(tf, "打开企业微信", 16, True, GREEN, PP_ALIGN.CENTER, Pt(8))
add_para(tf, "找到「优居虾」", 16, True, GREEN, PP_ALIGN.CENTER, Pt(8))
add_para(tf, "试着问一个问题！", 16, True, DARK_GREEN, PP_ALIGN.CENTER, Pt(16))

# 提示问题
suggestions = [
    "💡 试试问：「帮我看看本月南宁的签单数据」",
    "💡 试试问：「今天各城市的流量怎么样」",
    "💡 试试问：「给我创建一个房源跟进表」",
]
for i, s in enumerate(suggestions):
    add_text_box(slide, Inches(2), Inches(6.0) + Inches(i * 0.3), Inches(9.333), Inches(0.3),
                 s, 13, False, MID_GRAY, PP_ALIGN.CENTER, font_name='Microsoft YaHei')

add_slide_number(slide, 11)


# ==================== SLIDE 12: 结语 ====================
slide = prs.slides.add_slide(prs.slide_layouts[6])
add_bg(slide, GREEN)

# 装饰
shape = slide.shapes.add_shape(MSO_SHAPE.OVAL, Inches(-1), Inches(-1), Inches(5), Inches(5))
shape.fill.solid()
shape.fill.fore_color.rgb = DARK_GREEN
shape.line.fill.background()

shape = slide.shapes.add_shape(MSO_SHAPE.OVAL, Inches(10), Inches(5), Inches(5), Inches(5))
shape.fill.solid()
shape.fill.fore_color.rgb = DARK_GREEN
shape.line.fill.background()

# 主文案
add_text_box(slide, Inches(1.5), Inches(1.5), Inches(10.333), Inches(0.8),
             "\" AI不会取代房产中介", 36, True, WHITE, PP_ALIGN.CENTER, font_name='Microsoft YaHei')

add_text_box(slide, Inches(1.5), Inches(2.5), Inches(10.333), Inches(0.8),
             "但会用AI的中介", 36, True, LIGHT_GREEN, PP_ALIGN.CENTER, font_name='Microsoft YaHei')

add_text_box(slide, Inches(1.5), Inches(3.5), Inches(10.333), Inches(0.8),
             "会取代不会用的。\"", 36, True, WHITE, PP_ALIGN.CENTER, font_name='Microsoft YaHei')

add_rect(slide, Inches(5.5), Inches(4.6), Inches(2.333), Pt(2), LIGHT_GREEN)

add_text_box(slide, Inches(1.5), Inches(5.0), Inches(10.333), Inches(0.6),
             "优居虾不是替代人，是让人做更有价值的事。", 18, False, LIGHT_GREEN, PP_ALIGN.CENTER, font_name='Microsoft YaHei')

add_text_box(slide, Inches(1.5), Inches(5.8), Inches(10.333), Inches(0.6),
             "—— 优居虾 · 你的数字同事", 16, False, RGBColor(0xCC, 0xFF, 0xE6), PP_ALIGN.CENTER, font_name='Microsoft YaHei')

add_slide_number(slide, 12)


# ==================== SLIDE 13: 联系方式 ====================
slide = prs.slides.add_slide(prs.slide_layouts[6])
add_bg(slide, WHITE)
add_top_bar(slide)
add_footer_line(slide)

add_text_box(slide, Inches(1.5), Inches(1.5), Inches(10), Inches(0.8),
             "感谢聆听", 40, True, GREEN, PP_ALIGN.CENTER, font_name='Microsoft YaHei')

add_rect(slide, Inches(5.5), Inches(2.4), Inches(2.333), Pt(3), GREEN)

add_text_box(slide, Inches(2), Inches(3.0), Inches(9.333), Inches(0.5),
             "了解更多优居虾能力？欢迎交流！", 18, False, MID_GRAY, PP_ALIGN.CENTER, font_name='Microsoft YaHei')

# 联系信息框
add_rounded_rect(slide, Inches(3.5), Inches(3.8), Inches(6.333), Inches(2.0), LIGHT_GREEN)

contact_items = [
    "📍 出品方：优居集团 · 效率改革部",
    "🦐 产品名称：优居虾 AI 智能体",
    "💬 交互平台：企业微信",
    "📧 联系我们：欢迎扫码 / 面谈咨询",
]
for i, item in enumerate(contact_items):
    add_text_box(slide, Inches(4), Inches(4.0) + Inches(i * 0.42), Inches(5.5), Inches(0.4),
                 item, 14, False, DARK_GRAY, PP_ALIGN.CENTER, font_name='Microsoft YaHei')

add_slide_number(slide, 13)

# Save
output_path = "/root/.openclaw/workspace/优居虾AI效率革命_面向房产中介同行.pptx"
prs.save(output_path)
print(f"Saved to: {output_path}")
print(f"File size: {os.path.getsize(output_path)} bytes")
