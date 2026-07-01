#!/usr/bin/env python3
"""
UClaw培训课件 - 完整版（25-30页）
增加更多实践环节和详细内容
"""

from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from pptx.enum.shapes import MSO_SHAPE

RgbColor = RGBColor

# 颜色定义
YOUJU_GREEN = RgbColor(0x00, 0xA6, 0x51)
YOUJU_GREEN_DARK = RgbColor(0x00, 0x8C, 0x44)
YOUJU_GREEN_LIGHT = RgbColor(0xE6, 0xF7, 0xED)
YOUJU_GREEN_BG = RgbColor(0xF0, 0xF9, 0xF4)
WHITE = RgbColor(0xFF, 0xFF, 0xFF)
TEXT_PRIMARY = RgbColor(0x1A, 0x1A, 0x1A)
TEXT_SECONDARY = RgbColor(0x66, 0x66, 0x66)
ACCENT_ORANGE = RgbColor(0xFF, 0x95, 0x00)
ACCENT_BLUE = RgbColor(0x3B, 0x82, 0xF6)

def add_title(slide, text, left, top, width, height, size=Pt(32), color=YOUJU_GREEN):
    shape = slide.shapes.add_textbox(left, top, width, height)
    tf = shape.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = text
    p.font.size = size
    p.font.bold = True
    p.font.color.rgb = color
    p.font.name = "Microsoft YaHei"
    return shape

def add_body(slide, text, left, top, width, height, size=Pt(14), color=TEXT_SECONDARY):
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
        p.font.size = Pt(16)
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
        p.font.size = Pt(12)
        p.font.color.rgb = TEXT_SECONDARY
        p.font.name = "Microsoft YaHei"

def create_ppt():
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    
    slide_count = 0
    
    # ===== 第1页：封面 =====
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    slide_count += 1
    bg = add_rect(slide, Inches(0), Inches(0), Inches(13.333), Inches(7.5), YOUJU_GREEN_BG)
    header = add_rect(slide, Inches(0), Inches(0), Inches(13.333), Inches(0.15), YOUJU_GREEN)
    title_card = add_rect(slide, Inches(1.5), Inches(2), Inches(10.333), Inches(3), WHITE)
    add_title(slide, "AI时代的房产中介效率革命", Inches(2), Inches(2.5), Inches(9), Inches(1), Pt(44), YOUJU_GREEN)
    add_body(slide, "UClaw（优居虾）全流程提效实践", Inches(2), Inches(3.6), Inches(9), Inches(0.6), Pt(22), TEXT_SECONDARY)
    info = slide.shapes.add_textbox(Inches(2), Inches(5), Inches(9), Inches(1))
    tf = info.text_frame
    p = tf.paragraphs[0]
    p.text = "主讲：冉启荣  |  优居集团业务策略中心总经理\n2026年6月29日 · 优居集团总部"
    p.font.size = Pt(14)
    p.font.color.rgb = TEXT_SECONDARY
    p.font.name = "Microsoft YaHei"
    p.alignment = PP_ALIGN.CENTER
    footer = add_rect(slide, Inches(0), Inches(7.35), Inches(13.333), Inches(0.15), YOUJU_GREEN)
    
    # ===== 第2页：培训目标 =====
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    slide_count += 1
    add_rect(slide, Inches(0), Inches(0), Inches(13.333), Inches(7.5), WHITE)
    add_title(slide, "今日培训目标", Inches(0.8), Inches(0.5), Inches(11.733), Inches(0.8), Pt(32), YOUJU_GREEN)
    
    objectives = [
        ("🎯", "理解", "深入理解UClaw的核心能力和应用场景"),
        ("💡", "掌握", "掌握四大高频场景的操作方法"),
        ("🚀", "应用", "学会在实际工作中落地使用UClaw"),
        ("📈", "提升", "通过AI工具提升个人和团队效率"),
    ]
    for i, (icon, title, desc) in enumerate(objectives):
        row = i // 2
        col = i % 2
        left = Inches(0.8 + col * 6.2)
        top = Inches(1.8 + row * 2.5)
        add_card(slide, left, top, Inches(5.8), Inches(2.2), title, desc, icon)
    
    # ===== 第3页：议程详细 =====
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    slide_count += 1
    add_rect(slide, Inches(0), Inches(0), Inches(13.333), Inches(7.5), WHITE)
    add_title(slide, "培训议程（60分钟）", Inches(0.8), Inches(0.5), Inches(11.733), Inches(0.8), Pt(32), YOUJU_GREEN)
    
    agenda = [
        ("10 min", "第一部分：认识UClaw", "产品定位、核心能力、差异化优势"),
        ("15 min", "第二部分：四大核心场景", "房源匹配、客户跟进、数据问答、联卖协作"),
        ("15 min", "第三部分：实践演练", "现场操作演示、真实案例、互动体验"),
        ("10 min", "第四部分：落地方法", "实施步骤、成功关键、风险边界"),
        ("10 min", "第五部分：Q&A", "现场提问、讨论交流"),
    ]
    
    for i, (time, title, desc) in enumerate(agenda):
        top = Inches(1.5 + i * 1.1)
        # 时间标签
        time_bg = add_rect(slide, Inches(0.8), top, Inches(1.5), Inches(0.8), YOUJU_GREEN)
        tb = slide.shapes.add_textbox(Inches(0.8), top + Pt(8), Inches(1.5), Inches(0.6))
        tf = tb.text_frame
        p = tf.paragraphs[0]
        p.text = time
        p.font.size = Pt(12)
        p.font.bold = True
        p.font.color.rgb = WHITE
        p.font.name = "Microsoft YaHei"
        p.alignment = PP_ALIGN.CENTER
        
        # 标题
        tb = slide.shapes.add_textbox(Inches(2.5), top + Pt(4), Inches(4), Inches(0.4))
        tf = tb.text_frame
        p = tf.paragraphs[0]
        p.text = title
        p.font.size = Pt(16)
        p.font.bold = True
        p.font.color.rgb = TEXT_PRIMARY
        p.font.name = "Microsoft YaHei"
        
        # 描述
        tb = slide.shapes.add_textbox(Inches(2.5), top + Inches(0.4), Inches(10), Inches(0.5))
        tf = tb.text_frame
        p = tf.paragraphs[0]
        p.text = desc
        p.font.size = Pt(12)
        p.font.color.rgb = TEXT_SECONDARY
        p.font.name = "Microsoft YaHei"
    
    # ===== 第4页：为什么是现在 =====
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    slide_count += 1
    add_rect(slide, Inches(0), Inches(0), Inches(13.333), Inches(7.5), YOUJU_GREEN_BG)
    add_title(slide, "为什么是现在？", Inches(0.8), Inches(0.5), Inches(11.733), Inches(0.8), Pt(32), YOUJU_GREEN)
    
    trends = [
        ("🤖", "AI 能力成熟", "大模型从'玩具'变成'工具'，对话式交互门槛大幅降低"),
        ("📊", "数据已经在线", "ERP、房源、客户、交易系统沉淀了海量可用数据"),
        ("⚡", "效率竞争加剧", "客户响应速度、房源匹配精度决定成交转化率"),
    ]
    
    for i, (icon, title, desc) in enumerate(trends):
        left = Inches(0.8 + i * 4.2)
        add_card(slide, left, Inches(1.8), Inches(3.9), Inches(2.5), title, desc, icon)
    
    # 结论
    con_card = add_rect(slide, Inches(0.8), Inches(4.8), Inches(11.733), Inches(1.2), YOUJU_GREEN)
    con_box = slide.shapes.add_textbox(Inches(1), Inches(5), Inches(11.333), Inches(0.8))
    tf = con_box.text_frame
    p = tf.paragraphs[0]
    p.text = "结论：现在不是'要不要用 AI'，而是'如何让 AI 真正嵌入业务流程'"
    p.font.size = Pt(16)
    p.font.bold = True
    p.font.color.rgb = WHITE
    p.font.name = "Microsoft YaHei"
    p.alignment = PP_ALIGN.CENTER
    
    # ===== 第5页：行业痛点详细 =====
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    slide_count += 1
    add_rect(slide, Inches(0), Inches(0), Inches(13.333), Inches(7.5), WHITE)
    add_title(slide, "房产中介的五大痛点", Inches(0.8), Inches(0.5), Inches(11.733), Inches(0.8), Pt(28), YOUJU_GREEN)
    
    pains = [
        ("🔍", "找房效率低", "30 min/组", "房源信息分散，手动筛选耗时，匹配精准度不稳定"),
        ("📞", "跟进易遗漏", "遗漏率 40%", "客户量大、节点多，跟进提醒靠记忆，容易错失商机"),
        ("📊", "数据汇总慢", "3 天/份", "日报/月报靠手工粘贴，数据收集动辄 2-3 天"),
        ("🤝", "联卖协同难", "匹配低 50%", "跨店房源客源割裂，匹配低效，分佣核算复杂"),
        ("⏰", "时间被琐事占据", "60%", "经纪人每天60%时间花在低价值事务上"),
    ]
    
    for i, (icon, title, metric, desc) in enumerate(pains):
        row = i // 2
        col = i % 2
        left = Inches(0.8 + col * 6.2)
        top = Inches(1.5 + row * 2.6)
        add_card(slide, left, top, Inches(5.8), Inches(2.2), f"{title} ({metric})", desc, icon)
    
    # ===== 第6页：UClaw是什么 =====
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    slide_count += 1
    add_rect(slide, Inches(0), Inches(0), Inches(13.333), Inches(7.5), YOUJU_GREEN_BG)
    add_title(slide, "UClaw 是什么？", Inches(0.8), Inches(0.5), Inches(11.733), Inches(0.8), Pt(32), YOUJU_GREEN)
    
    # 定义卡片
    def_card = add_rect(slide, Inches(1), Inches(1.5), Inches(11.333), Inches(1.8), WHITE)
    def_box = slide.shapes.add_textbox(Inches(1.5), Inches(1.7), Inches(10.333), Inches(1.4))
    tf = def_box.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = "UClaw 是优居集团面向房产经纪业务打造的 AI 智能助手\n与优居ERP、房源、客户、交易系统深度打通，用自然语言对话即可调用业务数据与流程"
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
        add_card(slide, left, Inches(3.8), Inches(3.9), Inches(2.5), title, desc, icon)
    
    # ===== 第7页：通用AI vs 业务AI =====
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    slide_count += 1
    add_rect(slide, Inches(0), Inches(0), Inches(13.333), Inches(7.5), WHITE)
    add_title(slide, "通用 AI vs 业务 AI", Inches(0.8), Inches(0.5), Inches(11.733), Inches(0.8), Pt(28), YOUJU_GREEN)
    
    # 左侧：通用AI
    add_rect(slide, Inches(0.8), Inches(1.8), Inches(5.5), Inches(4.5), RgbColor(0xF5, 0xF5, 0xF5))
    tb = slide.shapes.add_textbox(Inches(1), Inches(2), Inches(5.1), Inches(0.5))
    tf = tb.text_frame
    p = tf.paragraphs[0]
    p.text = "❌ 通用 AI（如 ChatGPT）"
    p.font.size = Pt(16)
    p.font.bold = True
    p.font.color.rgb = RgbColor(0x99, 0x99, 0x99)
    p.font.name = "Microsoft YaHei"
    
    general = "• 不懂优居的业务流程\n• 无法访问优居的内部数据\n• 不能执行优居的系统操作\n• 回答通用但不够精准"
    tb = slide.shapes.add_textbox(Inches(1), Inches(2.7), Inches(5.1), Inches(3))
    tf = tb.text_frame
    p = tf.paragraphs[0]
    p.text = general
    p.font.size = Pt(13)
    p.font.color.rgb = TEXT_SECONDARY
    p.font.name = "Microsoft YaHei"
    p.line_spacing = 1.5
    
    # 右侧：UClaw
    add_rect(slide, Inches(7), Inches(1.8), Inches(5.5), Inches(4.5), YOUJU_GREEN_LIGHT)
    tb = slide.shapes.add_textbox(Inches(7.2), Inches(2), Inches(5.1), Inches(0.5))
    tf = tb.text_frame
    p = tf.paragraphs[0]
    p.text = "✅ UClaw 业务 AI"
    p.font.size = Pt(16)
    p.font.bold = True
    p.font.color.rgb = YOUJU_GREEN
    p.font.name = "Microsoft YaHei"
    
    uclaw = "• 深度理解优居业务流程\n• 实时访问房源/客户/交易数据\n• 直接操作系统执行任务\n• 回答精准且可执行"
    tb = slide.shapes.add_textbox(Inches(7.2), Inches(2.7), Inches(5.1), Inches(3))
    tf = tb.text_frame
    p = tf.paragraphs[0]
    p.text = uclaw
    p.font.size = Pt(13)
    p.font.color.rgb = YOUJU_GREEN_DARK
    p.font.name = "Microsoft YaHei"
    p.line_spacing = 1.5
    
    # ===== 第8页：能力全景 =====
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    slide_count += 1
    add_rect(slide, Inches(0), Inches(0), Inches(13.333), Inches(7.5), YOUJU_GREEN_BG)
    add_title(slide, "UClaw 能力全景", Inches(0.8), Inches(0.5), Inches(11.733), Inches(0.8), Pt(28), YOUJU_GREEN)
    
    # 中心
    center = slide.shapes.add_shape(MSO_SHAPE.OVAL, Inches(5.5), Inches(3), Inches(2.333), Inches(1.5))
    center.fill.solid()
    center.fill.fore_color.rgb = YOUJU_GREEN
    center.line.fill.background()
    
    tb = slide.shapes.add_textbox(Inches(5.5), Inches(3.5), Inches(2.333), Inches(0.5))
    tf = tb.text_frame
    p = tf.paragraphs[0]
    p.text = "UClaw\n超级入口"
    p.font.size = Pt(14)
    p.font.bold = True
    p.font.color.rgb = WHITE
    p.font.name = "Microsoft YaHei"
    p.alignment = PP_ALIGN.CENTER
    
    # 四个模块
    modules = [
        ("🏠", "房源匹配", Inches(1.5), Inches(2.5)),
        ("👥", "客户跟进", Inches(9.5), Inches(2.5)),
        ("📊", "数据问答", Inches(1.5), Inches(4.5)),
        ("🤝", "联卖协作", Inches(9.5), Inches(4.5)),
    ]
    
    for icon, title, left, top in modules:
        add_card(slide, left, top, Inches(2.5), Inches(1.5), title, "", icon)
    
    # ===== 第9-16页：八大实践场景（每场景一页） =====
    scenarios = [
        ("场景 ①", "智能房源匹配", 
         "客户需求一句话，AI 秒级配盘 + 自动生成带看方案",
         "客户：想找青秀区三房，预算100万，近地铁\n\nUClaw：为您匹配到5套房源——\n1. XX花园 89㎡ 98万 地铁500米\n2. XX苑 95㎡ 102万 地铁800米\n...\n已生成带看路线，预计用时2小时",
         "⏱️ 时间节省：90%", "🎯 精准度：提升80%"),
        
        ("场景 ②", "客户跟进自动化", 
         "从'人盯人'到'AI 自动提醒 + 推荐话术'",
         "UClaw：提醒！客户【张先生】看房后3天未跟进\n\n建议跟进话术：\n'张先生您好，上次看的XX花园那套还在，最近有2组客户也在关注，您考虑得怎么样了？'\n\n点击发送 → 自动记录跟进",
         "📈 跟进率：提升至95%", "😊 客户满意度：显著提升"),
        
        ("场景 ③", "经营数据秒查秒答", 
         "从'3 天等报告'到'3 分钟出结果'",
         "店长：这个月各门店业绩怎么样？\n\nUClaw：本月业绩汇总——\n青秀店：38单（目标50单，76%）\n西乡塘店：28单（目标40单，70%）\n江南店：22单（目标35单，63%）\n建议：江南店需加强带看转化",
         "⚡ 查询速度：提升98%", "📊 决策效率：实时可控"),
        
        ("场景 ④", "联卖协作提效", 
         "跨店房源客源精准匹配，分佣自动核算",
         "经纪人：我有客户想买青秀区三房，有没有其他店的房源？\n\nUClaw：匹配到3套跨店房源——\n• 西乡塘店：XX花园 95㎡ 105万\n• 江南店：XX苑 88㎡ 98万\n联卖分佣比例已自动计算，确认后推送给对方经纪人",
         "🤝 匹配率：提升至90%", "💰 分佣核算：自动准确"),
        
        ("场景 ⑤", "晨会数据快速准备", 
         "每天早上自动推送昨日业绩，无需手动汇总",
         "店长：昨天各门店业绩怎么样？\n\nUClaw：昨日业绩汇总——\n青秀店：签单9单（二手房3+租赁5+新房1）\n西乡塘店：签单7单（二手房2+租赁4+新房1）\n江南店：签单5单（二手房1+租赁3+新房1）\n今日重点：跟进昨日带看未成交客户",
         "⏰ 准备时间：从30分钟→3分钟", "📈 数据准确率：100%"),
        
        ("场景 ⑥", "成交喜报自动生成", 
         "签单后自动生成喜报，快速分享",
         "经纪人：刚签了青秀区XX花园三居室，客户李先生，成交价128万\n\nUClaw：✅ 喜报已生成！\n🎨 海报版：精美图片，可直接发工作群\n💬 文字版：「🎉 喜报！成功签约XX花园三居室，成交价128万，感谢客户信任！」",
         "🎨 生成时间：从15分钟→10秒", "📱 传播效率：即时分享"),
        
        ("场景 ⑦", "知识问答随时查", 
         "公司制度、交易流程、政策法规随时问",
         "新人：二手房过户需要什么材料？\n\nUClaw：二手房过户所需材料清单：\n1. 买卖双方身份证原件\n2. 不动产权证\n3. 契税完税证明\n4. 买卖合同\n5. ...（完整清单）",
         "📚 查询时间：秒级响应", "🎓 新人上手：从1个月→1周"),
        
        ("场景 ⑧", "智能表格管理", 
         "一句话创建表格，自动录入数据",
         "经纪人：帮我建一个客户跟进表，字段：姓名、电话、需求区域、预算、意向度\n\nUClaw：✅ 已创建「客户跟进表」\n现在可以直接录入：\n「新增客户：张三，138xxxx，青秀区，预算100万，意向度高」",
         "📋 建表时间：从15分钟→10秒", "📝 数据录入：自动整理"),
    ]
    
    for tag, title, subtitle, demo, metric1, metric2 in scenarios:
        slide = prs.slides.add_slide(prs.slide_layouts[6])
        slide_count += 1
        add_rect(slide, Inches(0), Inches(0), Inches(13.333), Inches(7.5), WHITE)
        
        # 顶部色块
        header = add_rect(slide, Inches(0), Inches(0), Inches(13.333), Inches(1.8), YOUJU_GREEN)
        
        # 标签
        tb = slide.shapes.add_textbox(Inches(0.8), Inches(0.3), Inches(2), Inches(0.4))
        tf = tb.text_frame
        p = tf.paragraphs[0]
        p.text = tag
        p.font.size = Pt(14)
        p.font.color.rgb = WHITE
        p.font.name = "Microsoft YaHei"
        
        # 标题
        tb = slide.shapes.add_textbox(Inches(0.8), Inches(0.7), Inches(11.733), Inches(0.6))
        tf = tb.text_frame
        p = tf.paragraphs[0]
        p.text = title
        p.font.size = Pt(28)
        p.font.bold = True
        p.font.color.rgb = WHITE
        p.font.name = "Microsoft YaHei"
        
        # 副标题
        tb = slide.shapes.add_textbox(Inches(0.8), Inches(1.3), Inches(11.733), Inches(0.4))
        tf = tb.text_frame
        p = tf.paragraphs[0]
        p.text = subtitle
        p.font.size = Pt(14)
        p.font.color.rgb = YOUJU_GREEN_LIGHT
        p.font.name = "Microsoft YaHei"
        
        # Demo卡片
        demo_card = add_rect(slide, Inches(0.8), Inches(2.2), Inches(11.733), Inches(3.5), YOUJU_GREEN_BG)
        demo_box = slide.shapes.add_textbox(Inches(1), Inches(2.4), Inches(11.333), Inches(3.1))
        tf = demo_box.text_frame
        tf.word_wrap = True
        p = tf.paragraphs[0]
        p.text = demo
        p.font.size = Pt(13)
        p.font.color.rgb = YOUJU_GREEN_DARK
        p.font.name = "Microsoft YaHei"
        p.line_spacing = 1.5
        
        # 指标
        m1_card = add_rect(slide, Inches(0.8), Inches(6), Inches(5.5), Inches(0.9), WHITE, YOUJU_GREEN)
        m1_box = slide.shapes.add_textbox(Inches(1), Inches(6.2), Inches(5.3), Inches(0.5))
        tf = m1_box.text_frame
        p = tf.paragraphs[0]
        p.text = metric1
        p.font.size = Pt(14)
        p.font.bold = True
        p.font.color.rgb = YOUJU_GREEN
        p.font.name = "Microsoft YaHei"
        p.alignment = PP_ALIGN.CENTER
        
        m2_card = add_rect(slide, Inches(7), Inches(6), Inches(5.5), Inches(0.9), WHITE, ACCENT_ORANGE)
        m2_box = slide.shapes.add_textbox(Inches(7.2), Inches(6.2), Inches(5.3), Inches(0.5))
        tf = m2_box.text_frame
        p = tf.paragraphs[0]
        p.text = metric2
        p.font.size = Pt(14)
        p.font.bold = True
        p.font.color.rgb = ACCENT_ORANGE
        p.font.name = "Microsoft YaHei"
        p.alignment = PP_ALIGN.CENTER
    
    # ===== 第17页：实践环节 - 现场演示 =====
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    slide_count += 1
    add_rect(slide, Inches(0), Inches(0), Inches(13.333), Inches(7.5), YOUJU_GREEN_BG)
    add_title(slide, "实践环节：现场演示", Inches(0.8), Inches(0.5), Inches(11.733), Inches(0.8), Pt(32), YOUJU_GREEN)
    
    demos = [
        ("演示 1", "房源匹配", "现场输入客户需求，看UClaw如何秒级配盘"),
        ("演示 2", "数据查询", "现场查询某门店业绩数据"),
        ("演示 3", "跟进提醒", "模拟客户跟进场景，展示自动提醒"),
        ("演示 4", "喜报生成", "现场生成成交喜报"),
    ]
    
    for i, (tag, title, desc) in enumerate(demos):
        left = Inches(0.8 + (i % 2) * 6.2)
        top = Inches(1.8 + (i // 2) * 2.5)
        
        # 卡片
        card = add_rect(slide, left, top, Inches(5.8), Inches(2.2), WHITE)
        
        # 标签
        tag_bg = add_rect(slide, left + Pt(12), top + Pt(12), Inches(1), Inches(0.35), YOUJU_GREEN)
        tb = slide.shapes.add_textbox(left + Pt(12), top + Pt(14), Inches(1), Inches(0.3))
        tf = tb.text_frame
        p = tf.paragraphs[0]
        p.text = tag
        p.font.size = Pt(11)
        p.font.bold = True
        p.font.color.rgb = WHITE
        p.font.name = "Microsoft YaHei"
        p.alignment = PP_ALIGN.CENTER
        
        # 标题
        tb = slide.shapes.add_textbox(left + Pt(12), top + Inches(0.6), Inches(5.8) - Pt(24), Inches(0.4))
        tf = tb.text_frame
        p = tf.paragraphs[0]
        p.text = title
        p.font.size = Pt(18)
        p.font.bold = True
        p.font.color.rgb = TEXT_PRIMARY
        p.font.name = "Microsoft YaHei"
        
        # 描述
        tb = slide.shapes.add_textbox(left + Pt(12), top + Inches(1), Inches(5.8) - Pt(24), Inches(1))
        tf = tb.text_frame
        tf.word_wrap = True
        p = tf.paragraphs[0]
        p.text = desc
        p.font.size = Pt(12)
        p.font.color.rgb = TEXT_SECONDARY
        p.font.name = "Microsoft YaHei"
    
    # ===== 第18页：实践环节 - 分组练习 =====
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    slide_count += 1
    add_rect(slide, Inches(0), Inches(0), Inches(13.333), Inches(7.5), WHITE)
    add_title(slide, "实践环节：分组练习", Inches(0.8), Inches(0.5), Inches(11.733), Inches(0.8), Pt(32), YOUJU_GREEN)
    
    practice = [
        ("练习 1", "房源匹配实战", "每组提供一个真实客户需求，用UClaw进行匹配，讨论匹配结果"),
        ("练习 2", "数据问答挑战", "每组提出3个业务数据问题，看谁能最快得到答案"),
        ("练习 3", "跟进话术设计", "针对特定客户场景，用UClaw生成跟进话术并优化"),
    ]
    
    for i, (tag, title, desc) in enumerate(practice):
        top = Inches(1.5 + i * 1.8)
        
        # 标签
        tag_bg = add_rect(slide, Inches(0.8), top, Inches(1.2), Inches(0.5), YOUJU_GREEN)
        tb = slide.shapes.add_textbox(Inches(0.8), top + Pt(6), Inches(1.2), Inches(0.4))
        tf = tb.text_frame
        p = tf.paragraphs[0]
        p.text = tag
        p.font.size = Pt(14)
        p.font.bold = True
        p.font.color.rgb = WHITE
        p.font.name = "Microsoft YaHei"
        p.alignment = PP_ALIGN.CENTER
        
        # 标题
        tb = slide.shapes.add_textbox(Inches(2.2), top + Pt(4), Inches(4), Inches(0.4))
        tf = tb.text_frame
        p = tf.paragraphs[0]
        p.text = title
        p.font.size = Pt(18)
        p.font.bold = True
        p.font.color.rgb = TEXT_PRIMARY
        p.font.name = "Microsoft YaHei"
        
        # 描述
        tb = slide.shapes.add_textbox(Inches(2.2), top + Inches(0.5), Inches(10), Inches(1))
        tf = tb.text_frame
        tf.word_wrap = True
        p = tf.paragraphs[0]
        p.text = desc
        p.font.size = Pt(13)
        p.font.color.rgb = TEXT_SECONDARY
        p.font.name = "Microsoft YaHei"
        p.line_spacing = 1.4
    
    # ===== 第19页：真实案例 =====
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    slide_count += 1
    add_rect(slide, Inches(0), Inches(0), Inches(13.333), Inches(7.5), YOUJU_GREEN_BG)
    add_title(slide, "真实案例：南宁试点门店", Inches(0.8), Inches(0.5), Inches(11.733), Inches(0.8), Pt(28), YOUJU_GREEN)
    
    # 案例卡片
    case_card = add_rect(slide, Inches(0.8), Inches(1.5), Inches(11.733), Inches(5.5), WHITE)
    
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
    
    case_box = slide.shapes.add_textbox(Inches(1), Inches(1.7), Inches(11.333), Inches(5.1))
    tf = case_box.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = case_content
    p.font.size = Pt(13)
    p.font.color.rgb = YOUJU_GREEN_DARK
    p.font.name = "Microsoft YaHei"
    p.line_spacing = 1.5
    
    # ===== 第20页：落地四步法 =====
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    slide_count += 1
    add_rect(slide, Inches(0), Inches(0), Inches(13.333), Inches(7.5), YOUJU_GREEN_BG)
    add_title(slide, "落地四步法", Inches(0.8), Inches(0.5), Inches(11.733), Inches(0.8), Pt(32), YOUJU_GREEN)
    
    steps = [
        ("01", "系统接入", "1周", "完成UClaw与ERP、房源、客户系统的数据对接"),
        ("02", "试点验证", "2周", "选择1-2家门店试点，收集反馈，优化场景"),
        ("03", "培训推广", "1周", "制作操作手册，开展全员培训"),
        ("04", "规模化应用", "持续", "全公司推广，持续迭代优化"),
    ]
    
    for i, (num, title, time, desc) in enumerate(steps):
        left = Inches(0.8 + i * 3.2)
        
        # 卡片
        card = add_rect(slide, left, Inches(1.8), Inches(2.9), Inches(4.5), WHITE)
        
        # 编号
        circle = slide.shapes.add_shape(MSO_SHAPE.OVAL, left + Inches(1.2), Inches(2), Inches(0.5), Inches(0.5))
        circle.fill.solid()
        circle.fill.fore_color.rgb = YOUJU_GREEN
        circle.line.fill.background()
        
        tb = slide.shapes.add_textbox(left + Inches(1.2), Inches(2.1), Inches(0.5), Inches(0.3))
        tf = tb.text_frame
        p = tf.paragraphs[0]
        p.text = num
        p.font.size = Pt(18)
        p.font.bold = True
        p.font.color.rgb = WHITE
        p.font.name = "Microsoft YaHei"
        p.alignment = PP_ALIGN.CENTER
        
        # 标题
        tb = slide.shapes.add_textbox(left + Pt(12), Inches(2.8), Inches(2.9) - Pt(24), Inches(0.4))
        tf = tb.text_frame
        p = tf.paragraphs[0]
        p.text = title
        p.font.size = Pt(16)
        p.font.bold = True
        p.font.color.rgb = YOUJU_GREEN
        p.font.name = "Microsoft YaHei"
        
        # 时间
        time_bg = add_rect(slide, left + Inches(0.9), Inches(3.3), Inches(1.1), Inches(0.3), YOUJU_GREEN_LIGHT)
        tb = slide.shapes.add_textbox(left + Inches(0.9), Inches(3.32), Inches(1.1), Inches(0.26))
        tf = tb.text_frame
        p = tf.paragraphs[0]
        p.text = time
        p.font.size = Pt(11)
        p.font.color.rgb = YOUJU_GREEN
        p.font.name = "Microsoft YaHei"
        p.alignment = PP_ALIGN.CENTER
        
        # 描述
        tb = slide.shapes.add_textbox(left + Pt(12), Inches(3.8), Inches(2.9) - Pt(24), Inches(1.5))
        tf = tb.text_frame
        tf.word_wrap = True
        p = tf.paragraphs[0]
        p.text = desc
        p.font.size = Pt(11)
        p.font.color.rgb = TEXT_SECONDARY
        p.font.name = "Microsoft YaHei"
        p.line_spacing = 1.3
    
    # ===== 第21页：成功关键因素 =====
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    slide_count += 1
    add_rect(slide, Inches(0), Inches(0), Inches(13.333), Inches(7.5), WHITE)
    add_title(slide, "成功关键因素", Inches(0.8), Inches(0.5), Inches(11.733), Inches(0.8), Pt(32), YOUJU_GREEN)
    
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
        top = Inches(1.8 + row * 2.5)
        add_card(slide, left, top, Inches(5.8), Inches(2.2), title, desc, icon)
    
    # ===== 第22页：AI边界 =====
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    slide_count += 1
    add_rect(slide, Inches(0), Inches(0), Inches(13.333), Inches(7.5), YOUJU_GREEN_BG)
    add_title(slide, "AI 不是万能的：UClaw 的边界", Inches(0.8), Inches(0.5), Inches(11.733), Inches(0.8), Pt(28), YOUJU_GREEN)
    
    boundaries = [
        ("✅", "AI 擅长的", ["数据查询与汇总", "标准化文案生成", "定时提醒与推送", "信息匹配与推荐"], YOUJU_GREEN),
        ("❌", "AI 不擅长的", ["复杂谈判策略", "人情世故判断", "最终决策责任", "情感深度沟通"], RgbColor(0xEF, 0x44, 0x44)),
        ("⚠️", "需人机协作的", ["重要客户谈判", "复杂纠纷处理", "个性化服务设计"], ACCENT_ORANGE),
    ]
    
    for i, (icon, title, items, color) in enumerate(boundaries):
        left = Inches(0.8 + i * 4.2)
        
        # 卡片
        card = add_rect(slide, left, Inches(1.8), Inches(3.9), Inches(4.8), WHITE)
        
        # 顶部色条
        color_bar = add_rect(slide, left, Inches(1.8), Inches(3.9), Inches(0.5), color)
        
        # 标题
        tb = slide.shapes.add_textbox(left + Pt(12), Inches(1.9), Inches(3.9) - Pt(24), Inches(0.4))
        tf = tb.text_frame
        p = tf.paragraphs[0]
        p.text = f"{icon} {title}"
        p.font.size = Pt(16)
        p.font.bold = True
        p.font.color.rgb = WHITE
        p.font.name = "Microsoft YaHei"
        
        # 列表
        y = Inches(2.5)
        for item in items:
            tb = slide.shapes.add_textbox(left + Pt(16), y, Inches(3.9) - Pt(32), Inches(0.7))
            tf = tb.text_frame
            tf.word_wrap = True
            p = tf.paragraphs[0]
            p.text = f"• {item}"
            p.font.size = Pt(12)
            p.font.color.rgb = TEXT_SECONDARY
            p.font.name = "Microsoft YaHei"
            y += Inches(0.7)
    
    # ===== 第23页：Q&A =====
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    slide_count += 1
    add_rect(slide, Inches(0), Inches(0), Inches(13.333), Inches(7.5), WHITE)
    add_title(slide, "Q&A 互动环节", Inches(0.8), Inches(0.5), Inches(11.733), Inches(0.8), Pt(32), YOUJU_GREEN)
    
    questions = [
        "你最希望 UClaw 帮你解决哪个业务场景？",
        "你所在的门店目前最大的效率瓶颈是什么？",
        "如果 UClaw 能帮你每天省 1 小时，你会把这部分时间用在什么上？",
        "你觉得推行 UClaw 最大的阻力会是什么？",
    ]
    
    for i, q in enumerate(questions):
        top = Inches(1.8 + i * 1.3)
        
        # 编号圆圈
        circle = slide.shapes.add_shape(MSO_SHAPE.OVAL, Inches(1), top + Pt(4), Pt(32), Pt(32))
        circle.fill.solid()
        circle.fill.fore_color.rgb = YOUJU_GREEN
        circle.line.fill.background()
        
        tb = slide.shapes.add_textbox(Inches(1), top + Pt(8), Inches(0.5), Inches(0.3))
        tf = tb.text_frame
        p = tf.paragraphs[0]
        p.text = str(i + 1)
        p.font.size = Pt(14)
        p.font.bold = True
        p.font.color.rgb = WHITE
        p.font.name = "Microsoft YaHei"
        p.alignment = PP_ALIGN.CENTER
        
        # 问题
        tb = slide.shapes.add_textbox(Inches(1.8), top, Inches(10.5), Inches(1))
        tf = tb.text_frame
        tf.word_wrap = True
        p = tf.paragraphs[0]
        p.text = q
        p.font.size = Pt(16)
        p.font.color.rgb = TEXT_PRIMARY
        p.font.name = "Microsoft YaHei"
        p.line_spacing = 1.3
    
    # ===== 第24页：总结 =====
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    slide_count += 1
    add_rect(slide, Inches(0), Inches(0), Inches(13.333), Inches(7.5), YOUJU_GREEN)
    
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
    
    keywords = slide.shapes.add_textbox(Inches(1), Inches(4.5), Inches(11.333), Inches(0.8))
    tf = keywords.text_frame
    p = tf.paragraphs[0]
    p.text = "找房更快 · 跟进更准 · 数据更清 · 协作更顺"
    p.font.size = Pt(22)
    p.font.color.rgb = YOUJU_GREEN_LIGHT
    p.font.name = "Microsoft YaHei"
    p.alignment = PP_ALIGN.CENTER
    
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
    
    # ===== 第25页：附录 - 快速上手指南 =====
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    slide_count += 1
    add_rect(slide, Inches(0), Inches(0), Inches(13.333), Inches(7.5), YOUJU_GREEN_BG)
    add_title(slide, "附录：快速上手指南", Inches(0.8), Inches(0.5), Inches(11.733), Inches(0.8), Pt(28), YOUJU_GREEN)
    
    guide = """第一步：打开企业微信
• 找到「UClaw」应用，点击进入

第二步：开始对话
• 像和同事聊天一样，用自然语言描述你的需求
• 例如：「帮我查一下昨天的业绩数据」

第三步：查看结果
• UClaw会立即返回结果或执行操作
• 如有需要，可以进一步追问或调整

常用指令示例：
• 「帮我匹配青秀区三房，预算100万」
• 「提醒我明天跟进张先生」
• 「生成昨日业绩日报」
• 「查询XX小区最近成交数据」"""
    
    guide_card = add_rect(slide, Inches(0.8), Inches(1.5), Inches(11.733), Inches(5.5), WHITE)
    guide_box = slide.shapes.add_textbox(Inches(1), Inches(1.7), Inches(11.333), Inches(5.1))
    tf = guide_box.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = guide
    p.font.size = Pt(13)
    p.font.color.rgb = YOUJU_GREEN_DARK
    p.font.name = "Microsoft YaHei"
    p.line_spacing = 1.5
    
    # 保存
    output_path = "/root/.openclaw/workspace/presentation/UClaw_AI培训_完整版_25页.pptx"
    prs.save(output_path)
    print(f"PPT已生成: {output_path}")
    print(f"总页数: {slide_count}")
    
    return output_path

if __name__ == "__main__":
    create_ppt()
