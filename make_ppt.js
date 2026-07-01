#!/usr/bin/env node
const officegen = require('officegen');
const fs = require('fs');
const path = require('path');

const pptx = new officegen('pptx');

// Colors
const GREEN = '00A651';
const DARK_GREEN = '008C44';
const LIGHT_GREEN = 'E6F7ED';
const DARK_GRAY = '333333';
const MID_GRAY = '666666';
const WHITE = 'FFFFFF';

// Helper functions
function createSlideBase() {
    return {
        'type': 'slide',
        'option': {
            'slideLayout': 'LAYOUT_NONE'
        }
    };
}

function addBackground(slide, color) {
    slide.shapes.addShape(
        'rect',
        {
            x: 0, y: 0,
            cx: '100%', cy: '100%',
            shapeConfig: {
                fill: { type: 'solid', color: color }
            }
        }
    );
}

// ==================== SLIDE 1: 封面 ====================
let slide = pptx.makeNewSlide();
slide.name = '封面';
slide.addShape('rect', { x: 0, y: 0, cx: '41.25%', cy: '100%', fill: { color: GREEN } });

slide.addText('优居效率改革部出品', { x: '4.5%', y: '6.67%', cx: '25%', cy: '6.67%', font_size: 14, color: WHITE, bold: true });

slide.addText('优居虾', { x: '4.5%', y: '33.33%', cx: '33.75%', cy: '16%', font_size: 60, color: WHITE, bold: true });
slide.addText('AI时代，房产中介的效率革命', { x: '4.5%', y: '53.33%', cx: '33.75%', cy: '10.67%', font_size: 24, color: 'E6F7ED' });

slide.addText('当一个AI住进了公司', { x: '49.5%', y: '33.33%', cx: '45%', cy: '8%', font_size: 30, color: GREEN, bold: true });
slide.addText('—— 优居虾实战分享', { x: '49.5%', y: '44%', cx: '45%', cy: '6.67%', font_size: 20, color: MID_GRAY });

slide.addShape('line', { x: '49.5%', y: '53.33%', cx: '22.5%', cy: '0.5%', line: { color: GREEN, width: 3 } });

slide.addText('面向：房产中介同行\n时长：60分钟', { x: '49.5%', y: '60%', cx: '30%', cy: '12%', font_size: 16, color: MID_GRAY, align: 'left', line_spacing: 30 });

slide.addShape('ellipse', { x: '71.25%', y: '64%', cx: '26.25%', cy: '46.67%', fill: { color: LIGHT_GREEN } });

// ==================== SLIDE 2: 目录 ====================
slide = pptx.makeNewSlide();
slide.name = '目录';
slide.addShape('rect', { x: 0, y: 0, cx: '100%', cy: '1.07%', fill: { color: GREEN } });
slide.addShape('rect', { x: '3.75%', y: '94.67%', cx: '92.5%', cy: '0.13%', fill: { color: GREEN } });

slide.addText('目 录', { x: '4.5%', y: '4%', cx: '30%', cy: '8%', font_size: 36, color: GREEN, bold: true });
slide.addShape('rect', { x: '4.5%', y: '13.33%', cx: '22.5%', cy: '0.4%', fill: { color: GREEN } });

const parts = [
    ['01', '认识优居虾', '我是谁 / 我从哪来 / 我和别人的区别', '10分钟'],
    ['02', '优居虾能做什么？', '核心能力全景图 + 现场演示', '20分钟'],
    ['03', '优居虾 vs WorkBuddy', '同类产品横向对比', '10分钟'],
    ['04', 'AI给中小中介带来的价值', '痛点分析 / 解决方案 / 投入产出比', '15分钟'],
    ['05', '互动体验 + Q&A', '现场体验 & 交流答疑', '5分钟'],
];

parts.forEach((part, i) => {
    const y = 18 + i * 14;
    slide.addShape('roundRect', { x: '6%', y: `${y}%`, cx: '5.25%', cy: '9.33%', fill: { color: GREEN } });
    slide.addText(part[0], { x: '6%', y: `${y}%`, cx: '5.25%', cy: '9.33%', font_size: 24, color: WHITE, bold: true, align: 'center' });
    slide.addText(part[1], { x: '13.5%', y: `${y}%`, cx: '60%', cy: '5.33%', font_size: 18, color: DARK_GRAY, bold: true });
    slide.addText(part[2], { x: '13.5%', y: `${y + 5}%`, cx: '60%', cy: '4%', font_size: 12, color: MID_GRAY });
    slide.addText(part[3], { x: '78.75%', y: `${y}%`, cx: '15%', cy: '5.33%', font_size: 14, color: GREEN, bold: true, align: 'right' });
});

// ==================== SLIDE 3: 我是谁？ ====================
slide = pptx.makeNewSlide();
slide.name = '我是谁';
slide.addShape('rect', { x: 0, y: 0, cx: '100%', cy: '1.07%', fill: { color: GREEN } });
slide.addShape('rect', { x: '3.75%', y: '94.67%', cx: '92.5%', cy: '0.13%', fill: { color: GREEN } });

slide.addText('01  认识优居虾', { x: '4.5%', y: '2.67%', cx: '60%', cy: '8%', font_size: 28, color: GREEN, bold: true });
slide.addShape('rect', { x: '4.5%', y: '12%', cx: '22.5%', cy: '0.4%', fill: { color: GREEN } });
slide.addText('我是谁？', { x: '11.25%', y: '16%', cx: '77.5%', cy: '8%', font_size: 32, color: DARK_GRAY, bold: true });

const cards = [
    ['🤖', 'AI 智能体', '优居自研的数字员工\n不是APP，不是软件\n是一个「住在企业微信里的同事」'],
    ['💬', '零门槛交互', '不用下载、不用登录\n打开企业微信就能对话\n就像跟同事聊天一样简单'],
    ['⏰', '7×24 在线', '永不休息、随时响应\n半夜也能帮你查数据\n随叫随到，从不请假'],
];

cards.forEach((card, i) => {
    const x = 9 + i * 30;
    slide.addShape('roundRect', { x: `${x}%`, y: '29.33%', cx: '25.5%', cy: '46.67%', fill: { color: LIGHT_GREEN } });
    slide.addText(card[0], { x: `${x + 2}%`, y: '32%', cx: '21.5%', cy: '10.67%', font_size: 40, align: 'center' });
    slide.addText(card[1], { x: `${x + 2}%`, y: '45.33%', cx: '21.5%', cy: '5.33%', font_size: 18, color: GREEN, bold: true, align: 'center' });
    slide.addText(card[2], { x: `${x + 2}%`, y: '53.33%', cx: '21.5%', cy: '20%', font_size: 13, color: DARK_GRAY, align: 'center', line_spacing: 24 });
});

// ==================== SLIDE 4: 我从哪来？ ====================
slide = pptx.makeNewSlide();
slide.name = '我从哪来';
slide.addShape('rect', { x: 0, y: 0, cx: '100%', cy: '1.07%', fill: { color: GREEN } });
slide.addShape('rect', { x: '3.75%', y: '94.67%', cx: '92.5%', cy: '0.13%', fill: { color: GREEN } });

slide.addText('01  认识优居虾', { x: '4.5%', y: '2.67%', cx: '60%', cy: '8%', font_size: 28, color: GREEN, bold: true });
slide.addShape('rect', { x: '4.5%', y: '12%', cx: '22.5%', cy: '0.4%', fill: { color: GREEN } });
slide.addText('我从哪里来？', { x: '11.25%', y: '16%', cx: '77.5%', cy: '8%', font_size: 32, color: DARK_GRAY, bold: true });
slide.addText('优居效率改革部出品 — 从数据助手到全能数字员工的进化之路', { x: '11.25%', y: '25.33%', cx: '77.5%', cy: '5.33%', font_size: 14, color: MID_GRAY });

slide.addShape('rect', { x: '11.25%', y: '46.67%', cx: '75%', cy: '2%', fill: { color: GREEN } });

const timeline = [
    ['v0.1', '数据助手', 'MCP工具接入\n数据查询导出'],
    ['v0.2', '多技能Agent', '技能体系构建\n文档/表格/消息'],
    ['v0.3', '自动化任务', '定时任务/定时推送\n主动巡检告警'],
    ['v1.0', '全能数字员工', '完整业务能力\n记忆/自主学习'],
];

timeline.forEach((item, i) => {
    const x = 11.25 + i * 21;
    slide.addShape('ellipse', { x: `${x + 8}%`, y: '44%', cx: '3.75%', cy: '6.67%', fill: { color: i < 3 ? GREEN : DARK_GREEN } });
    slide.addText(item[0], { x: `${x + 8}%`, y: '44%', cx: '3.75%', cy: '6.67%', font_size: 11, color: WHITE, bold: true, align: 'center' });
    slide.addText(item[1], { x: `${x}%`, y: '57.33%', cx: '18.75%', cy: '5.33%', font_size: 16, color: DARK_GRAY, bold: true, align: 'center' });
    slide.addText(item[2], { x: `${x}%`, y: '62.67%', cx: '18.75%', cy: '14.67%', font_size: 12, color: MID_GRAY, align: 'center', line_spacing: 22 });
});

slide.addShape('roundRect', { x: '15%', y: '77.33%', cx: '70%', cy: '10.67%', fill: { color: GREEN } });
slide.addText('" 不是未来已来，是优居AI正在发生 "', { x: '18.75%', y: '78.67%', cx: '62.5%', cy: '8%', font_size: 18, color: WHITE, bold: true, align: 'center' });

// ==================== SLIDE 5: 核心能力全景图 ====================
slide = pptx.makeNewSlide();
slide.name = '核心能力';
slide.addShape('rect', { x: 0, y: 0, cx: '100%', cy: '1.07%', fill: { color: GREEN } });
slide.addShape('rect', { x: '3.75%', y: '94.67%', cx: '92.5%', cy: '0.13%', fill: { color: GREEN } });

slide.addText('02  优居虾能做什么？', { x: '4.5%', y: '2.67%', cx: '60%', cy: '8%', font_size: 28, color: GREEN, bold: true });
slide.addShape('rect', { x: '4.5%', y: '12%', cx: '22.5%', cy: '0.4%', fill: { color: GREEN } });
slide.addText('核心能力全景图', { x: '11.25%', y: '14.67%', cx: '77.5%', cy: '8%', font_size: 32, color: DARK_GRAY, bold: true });

const capabilities = [
    ['📊', '数据查询\n与报表', '流量/签单/带看\n转化率/佣金明细\n一句话导出报表'],
    ['📋', '智能表格\n管理', '自动创建表格\n写入数据生成视图\n跨系统数据整合'],
    ['📄', '文档处理', '读取PDF/PPT/Word\n提取关键信息\n自动生成摘要'],
    ['🗓️', '日程与\n会议管理', '创建会议/查日程\n管理待办事项\n团队协同安排'],
    ['📢', '消息推送', '定时推送日报\n数据异常告警\n自动巡检通知'],
    ['🤖', '自动化任务', '定时执行脚本\n主动巡检提醒\n7×24自动运行'],
    ['🌐', '网页搜索\n与分析', '竞品数据查询\n政策市场分析\n信息汇总提炼'],
];

capabilities.forEach((cap, i) => {
    const col = i % 4;
    const row = Math.floor(i / 4);
    const x = 6 + col * 23.25;
    const y = 26 + row * 37;
    
    slide.addShape('roundRect', { x: `${x}%`, y: `${y}%`, cx: '21%', cy: '33.33%', fill: { color: LIGHT_GREEN } });
    slide.addText(cap[0], { x: `${x + 1.5}%`, y: `${y + 1.33}%`, cx: '4.5%', cy: '6.67%', font_size: 28 });
    slide.addText(cap[1], { x: `${x + 7}%`, y: `${y + 1.33}%`, cx: '12.5%', cy: '8%', font_size: 15, color: GREEN, bold: true, line_spacing: 22 });
    slide.addText(cap[2], { x: `${x + 1.5}%`, y: `${y + 17.33}%`, cx: '18%', cy: '14.67%', font_size: 11, color: MID_GRAY, line_spacing: 20 });
});

// ==================== SLIDE 6: vs WorkBuddy ====================
slide = pptx.makeNewSlide();
slide.name = '对比';
slide.addShape('rect', { x: 0, y: 0, cx: '100%', cy: '1.07%', fill: { color: GREEN } });
slide.addShape('rect', { x: '3.75%', y: '94.67%', cx: '92.5%', cy: '0.13%', fill: { color: GREEN } });

slide.addText('03  优居虾 vs WorkBuddy', { x: '4.5%', y: '2.67%', cx: '60%', cy: '8%', font_size: 28, color: GREEN, bold: true });
slide.addShape('rect', { x: '4.5%', y: '12%', cx: '22.5%', cy: '0.4%', fill: { color: GREEN } });
slide.addText('不是工具之争，是「同事」与「工具」的区别', { x: '11.25%', y: '14.67%', cx: '77.5%', cy: '8%', font_size: 24, color: DARK_GRAY, bold: true });

const headers = ['对比维度', '🦐 优居虾', 'WorkBuddy'];
const cols = [
    ['交互方式', '企业微信直接对话，零门槛', '需要单独客户端/平台'],
    ['部署成本', '零部署，开箱即用', '需配置环境、安装依赖'],
    ['业务能力', '深度对接房产中介业务系统', '通用文档处理为主'],
    ['自动化', '定时任务、主动推送、自动巡检', '被动响应为主'],
    ['数据权限', '内置企微权限体系，安全可控', '需额外配置权限'],
    ['迭代速度', '40天10次迭代，按需定制', '标准化产品，定制周期长'],
    ['记忆能力', '长期记忆，越用越懂你', '每次对话独立，不记忆'],
];

const colWidths = [18.75, 41.25, 41.25];
let cx = 6;
headers.forEach((h, j) => {
    slide.addShape('rect', { x: `${cx}%`, y: '26.67%', cx: `${colWidths[j]}%`, cy: '6.67%', fill: { color: GREEN } });
    slide.addText(h, { x: `${cx}%`, y: '26.67%', cx: `${colWidths[j]}%`, cy: '6.67%', font_size: 14, color: WHITE, bold: true, align: 'center' });
    cx += colWidths[j];
});

cols.forEach((row, i) => {
    const y = 33.33 + i * 7.33;
    const bgColor = i % 2 === 0 ? LIGHT_GREEN : WHITE;
    cx = 6;
    row.forEach((cell, j) => {
        slide.addShape('rect', { x: `${cx}%`, y: `${y}%`, cx: `${colWidths[j]}%`, cy: '7.33%', fill: { color: bgColor }, line: { color: 'E0E0E0', width: 1 } });
        slide.addText(cell, { x: `${cx + 1}%`, y: `${y}%`, cx: `${colWidths[j] - 2}%`, cy: '7.33%', font_size: 12, color: j === 0 ? DARK_GRAY : (j === 1 ? GREEN : MID_GRAY), bold: j === 0, align: j === 0 ? 'left' : 'center' });
        cx += colWidths[j];
    });
});

slide.addShape('roundRect', { x: '15%', y: '85.33%', cx: '70%', cy: '8%', fill: { color: GREEN } });
slide.addText('" WorkBuddy是好工具，优居虾是懂你业务的数字同事 "', { x: '18.75%', y: '86.67%', cx: '62.5%', cy: '5.33%', font_size: 16, color: WHITE, bold: true, align: 'center' });

// ==================== SLIDE 7: 痛点 ====================
slide = pptx.makeNewSlide();
slide.name = '痛点';
slide.addShape('rect', { x: 0, y: 0, cx: '100%', cy: '1.07%', fill: { color: GREEN } });
slide.addShape('rect', { x: '3.75%', y: '94.67%', cx: '92.5%', cy: '0.13%', fill: { color: GREEN } });

slide.addText('04  AI给中小中介带来的价值', { x: '4.5%', y: '2.67%', cx: '60%', cy: '8%', font_size: 28, color: GREEN, bold: true });
slide.addShape('rect', { x: '4.5%', y: '12%', cx: '22.5%', cy: '0.4%', fill: { color: GREEN } });
slide.addText('中小房产中介的典型痛点', { x: '11.25%', y: '14.67%', cx: '77.5%', cy: '8%', font_size: 32, color: DARK_GRAY, bold: true });

const pains = [
    ['❌', '没有专职数据分析岗', '报表全靠人工Excel，每天花1-2小时拉数据'],
    ['❌', '信息分散在各系统', '找数据像大海捞针，跨平台查询效率极低'],
    ['❌', '管理粗放', '缺乏数据驱动的决策能力，靠感觉拍脑袋'],
    ['❌', '培训成本高', '新人上手慢，老员工带新人占用大量时间'],
    ['❌', '重复劳动多', '日报、周报、巡检全靠人工，容易遗漏'],
];

pains.forEach((pain, i) => {
    const y = 26.67 + i * 12;
    slide.addText(pain[0], { x: '11.25%', y: `${y}%`, cx: '3.75%', cy: '5.33%', font_size: 20 });
    slide.addText(pain[1], { x: '16.5%', y: `${y}%`, cx: '30%', cy: '5.33%', font_size: 16, color: DARK_GRAY, bold: true });
    slide.addText(pain[2], { x: '16.5%', y: `${y + 4.67}%`, cx: '67.5%', cy: '4%', font_size: 13, color: MID_GRAY });
    slide.addShape('rect', { x: '16.5%', y: `${y + 10}%`, cx: '67.5%', cy: '0.07%', fill: { color: LIGHT_GREEN } });
});

// ==================== SLIDE 8: 解决方案 ====================
slide = pptx.makeNewSlide();
slide.name = '解决方案';
slide.addShape('rect', { x: 0, y: 0, cx: '100%', cy: '1.07%', fill: { color: GREEN } });
slide.addShape('rect', { x: '3.75%', y: '94.67%', cx: '92.5%', cy: '0.13%', fill: { color: GREEN } });

slide.addText('04  AI给中小中介带来的价值', { x: '4.5%', y: '2.67%', cx: '60%', cy: '8%', font_size: 28, color: GREEN, bold: true });
slide.addShape('rect', { x: '4.5%', y: '12%', cx: '22.5%', cy: '0.4%', fill: { color: GREEN } });
slide.addText('优居虾的解决方案', { x: '11.25%', y: '14.67%', cx: '77.5%', cy: '8%', font_size: 32, color: DARK_GRAY, bold: true });

const solutions = [
    ['✅', '人人都是数据分析师', '用自然语言查数据，不用学SQL\n一句「帮我导出本月签单数据」就能搞定'],
    ['✅', '7×24小时数字员工', '一个AI顶半个运营团队\n自动处理日报、巡检、数据推送'],
    ['✅', '数据驱动决策', '随时看经营指标，不靠感觉\n转化率、带看量、签单量一目了然'],
    ['✅', '降低培训成本', '新人问AI比问老员工还快\n业务知识随时可查可问'],
    ['✅', '自动化释放人力', '重复工作交给AI\n人做更有价值的事'],
];

solutions.forEach((sol, i) => {
    const col = i % 3;
    const row = Math.floor(i / 3);
    const x = 6 + col * 31.5;
    const y = 26.67 + row * 37;
    
    slide.addShape('roundRect', { x: `${x}%`, y: `${y}%`, cx: '28.5%', cy: '33.33%', fill: { color: LIGHT_GREEN } });
    slide.addText(sol[0], { x: `${x + 1.5}%`, y: `${y + 2}%`, cx: '3.75%', cy: '5.33%', font_size: 20 });
    slide.addText(sol[1], { x: `${x + 6.75}%`, y: `${y + 2}%`, cx: '20.25%', cy: '5.33%', font_size: 16, color: GREEN, bold: true });
    slide.addText(sol[2], { x: `${x + 1.5}%`, y: `${y + 9.33}%`, cx: '25.5%', cy: '22.67%', font_size: 12, color: DARK_GRAY, line_spacing: 24 });
});

// ==================== SLIDE 9: 投入产出比 ====================
slide = pptx.makeNewSlide();
slide.name = '投入产出';
slide.addShape('rect', { x: 0, y: 0, cx: '100%', cy: '1.07%', fill: { color: GREEN } });
slide.addShape('rect', { x: '3.75%', y: '94.67%', cx: '92.5%', cy: '0.13%', fill: { color: GREEN } });

slide.addText('04  AI给中小中介带来的价值', { x: '4.5%', y: '2.67%', cx: '60%', cy: '8%', font_size: 28, color: GREEN, bold: true });
slide.addShape('rect', { x: '4.5%', y: '12%', cx: '22.5%', cy: '0.4%', fill: { color: GREEN } });
slide.addText('投入产出比 — 算一笔经济账', { x: '11.25%', y: '14.67%', cx: '77.5%', cy: '8%', font_size: 32, color: DARK_GRAY, bold: true });

// 传统方式
slide.addShape('roundRect', { x: '9%', y: '26.67%', cx: '37.5%', cy: '46.67%', fill: { color: 'FFF0F0' } });
slide.addText('传统方式', { x: '11.25%', y: '29.33%', cx: '30%', cy: '5.33%', font_size: 22, color: 'CC3333', bold: true });
slide.addShape('rect', { x: '11.25%', y: '36%', cx: '15%', cy: '0.27%', fill: { color: 'CC3333' } });

const trad = [
    '招1个数据运营：月薪 8,000+',
    '手动做报表：每天 1-2 小时',
    '新人培训：老员工占用大量时间',
    '重复劳动：日报/周报/巡检人工完成',
    '决策靠感觉：缺乏实时数据支撑',
];
trad.forEach((item, i) => {
    slide.addText('• ' + item, { x: '11.25%', y: `${38.67 + i * 6}%`, cx: '33%', cy: '5.33%', font_size: 13, color: DARK_GRAY });
});

// 优居虾方式
slide.addShape('roundRect', { x: '54%', y: '26.67%', cx: '37.5%', cy: '46.67%', fill: { color: LIGHT_GREEN } });
slide.addText('优居虾方式', { x: '56.25%', y: '29.33%', cx: '30%', cy: '5.33%', font_size: 22, color: GREEN, bold: true });
slide.addShape('rect', { x: '56.25%', y: '36%', cx: '15%', cy: '0.27%', fill: { color: GREEN } });

const youju = [
    '零额外人力成本，即开即用',
    '数据查询：秒级出结果',
    '新人问AI：随时可查可问',
    '自动化：日报/周报/巡检全自动',
    '数据驱动决策：实时指标看板',
];
youju.forEach((item, i) => {
    slide.addText('✓ ' + item, { x: '56.25%', y: `${38.67 + i * 6}%`, cx: '33%', cy: '5.33%', font_size: 13, color: DARK_GRAY });
});

slide.addText('效率提升：数据查询 小时级 → 秒级 ｜ 报表制作 天级 → 分钟级', { x: '15%', y: '77.33%', cx: '70%', cy: '6.67%', font_size: 16, color: GREEN, bold: true, align: 'center' });

// ==================== SLIDE 10: 演示场景 ====================
slide = pptx.makeNewSlide();
slide.name = '演示';
slide.addShape('rect', { x: 0, y: 0, cx: '100%', cy: '1.07%', fill: { color: GREEN } });
slide.addShape('rect', { x: '3.75%', y: '94.67%', cx: '92.5%', cy: '0.13%', fill: { color: GREEN } });

slide.addText('02  现场演示', { x: '4.5%', y: '2.67%', cx: '60%', cy: '8%', font_size: 28, color: GREEN, bold: true });
slide.addShape('rect', { x: '4.5%', y: '12%', cx: '22.5%', cy: '0.4%', fill: { color: GREEN } });
slide.addText('看优居虾如何实战', { x: '11.25%', y: '14.67%', cx: '77.5%', cy: '8%', font_size: 32, color: DARK_GRAY, bold: true });

const demos = [
    ['演示一', '📊 一句话导出报表', '「帮我导出本月签单数据」', '无需写SQL、无需拉表格\n优居虾直接生成Excel报表\n包含：签单量/带看量/转化率'],
    ['演示二', '📢 自动生成团队日报', '「给我看看今天的团队日报」', '自动汇总各城市数据\n生成结构化日报内容\n一键推送到管理群'],
    ['演示三', '📋 智能表格管理', '「帮我创建一个房源跟进表」', '自动创建智能表格\n设置字段和视图\n写入初始数据模板'],
];

demos.forEach((demo, i) => {
    const y = 26.67 + i * 22.67;
    
    slide.addShape('roundRect', { x: '9%', y: `${y}%`, cx: '9%', cy: '4.67%', fill: { color: GREEN } });
    slide.addText(demo[0], { x: '9%', y: `${y}%`, cx: '9%', cy: '4.67%', font_size: 12, color: WHITE, bold: true, align: 'center' });
    
    slide.addText(demo[1], { x: '19.5%', y: `${y}%`, cx: '30%', cy: '4.67%', font_size: 18, color: DARK_GRAY, bold: true });
    slide.addText(demo[2], { x: '19.5%', y: `${y + 6}%`, cx: '30%', cy: '4%', font_size: 12, color: GREEN });
    
    slide.addShape('roundRect', { x: '52.5%', y: `${y - 2.67}%`, cx: '37.5%', cy: '17.33%', fill: { color: LIGHT_GREEN } });
    slide.addText(demo[3], { x: '54%', y: `${y - 1.33}%`, cx: '34.5%', cy: '14.67%', font_size: 12, color: DARK_GRAY, line_spacing: 22 });
});

// ==================== SLIDE 11: 互动体验 ====================
slide = pptx.makeNewSlide();
slide.name = '互动';
slide.addShape('rect', { x: 0, y: 0, cx: '100%', cy: '1.07%', fill: { color: GREEN } });
slide.addShape('rect', { x: '3.75%', y: '94.67%', cx: '92.5%', cy: '0.13%', fill: { color: GREEN } });

slide.addText('05  互动体验 + Q&A', { x: '4.5%', y: '2.67%', cx: '60%', cy: '8%', font_size: 28, color: GREEN, bold: true });
slide.addShape('rect', { x: '4.5%', y: '12%', cx: '22.5%', cy: '0.4%', fill: { color: GREEN } });
slide.addText('现在，轮到你来试试！', { x: '11.25%', y: '16%', cx: '77.5%', cy: '8%', font_size: 32, color: DARK_GRAY, bold: true });

slide.addShape('roundRect', { x: '37.5%', y: '29.33%', cx: '25%', cy: '46.67%', fill: { color: LIGHT_GREEN }, line: { color: GREEN, width: 3 } });
slide.addText('📱', { x: '37.5%', y: '32%', cx: '25%', cy: '13.33%', font_size: 60, align: 'center' });
slide.addText('打开企业微信\n找到「优居虾」\n试着问一个问题！', { x: '37.5%', y: '46.67%', cx: '25%', cy: '26.67%', font_size: 16, color: GREEN, bold: true, align: 'center', line_spacing: 30 });

const hints = [
    '💡 试试问：「帮我看看本月南宁的签单数据」',
    '💡 试试问：「今天各城市的流量怎么样」',
    '💡 试试问：「给我创建一个房源跟进表」',
];
hints.forEach((hint, i) => {
    slide.addText(hint, { x: '15%', y: `${80 + i * 4}%`, cx: '70%', cy: '4%', font_size: 13, color: MID_GRAY, align: 'center' });
});

// ==================== SLIDE 12: 结语 ====================
slide = pptx.makeNewSlide();
slide.name = '结语';
slide.addShape('rect', { x: 0, y: 0, cx: '100%', cy: '100%', fill: { color: GREEN } });
slide.addShape('ellipse', { x: '-7.5%', y: '-13.33%', cx: '37.5%', cy: '66.67%', fill: { color: DARK_GREEN } });
slide.addShape('ellipse', { x: '75%', y: '66.67%', cx: '37.5%', cy: '66.67%', fill: { color: DARK_GREEN } });

slide.addText('" AI不会取代房产中介', { x: '11.25%', y: '20%', cx: '77.5%', cy: '10.67%', font_size: 36, color: WHITE, bold: true, align: 'center' });
slide.addText('但会用AI的中介', { x: '11.25%', y: '33.33%', cx: '77.5%', cy: '10.67%', font_size: 36, color: 'E6F7ED', bold: true, align: 'center' });
slide.addText('会取代不会用的。"', { x: '11.25%', y: '46.67%', cx: '77.5%', cy: '10.67%', font_size: 36, color: WHITE, bold: true, align: 'center' });

slide.addShape('rect', { x: '41.25%', y: '61.33%', cx: '17.5%', cy: '0.27%', fill: { color: 'E6F7ED' } });
slide.addText('优居虾不是替代人，是让人做更有价值的事。', { x: '11.25%', y: '66.67%', cx: '77.5%', cy: '8%', font_size: 18, color: 'E6F7ED', align: 'center' });
slide.addText('—— 优居虾 · 你的数字同事', { x: '11.25%', y: '77.33%', cx: '77.5%', cy: '6.67%', font_size: 16, color: 'CCFFE6', align: 'center' });

// ==================== SLIDE 13: 联系方式 ====================
slide = pptx.makeNewSlide();
slide.name = '联系方式';
slide.addShape('rect', { x: 0, y: 0, cx: '100%', cy: '1.07%', fill: { color: GREEN } });
slide.addShape('rect', { x: '3.75%', y: '94.67%', cx: '92.5%', cy: '0.13%', fill: { color: GREEN } });

slide.addText('感谢聆听', { x: '11.25%', y: '20%', cx: '77.5%', cy: '10.67%', font_size: 40, color: GREEN, bold: true, align: 'center' });
slide.addShape('rect', { x: '41.25%', y: '32%', cx: '17.5%', cy: '0.4%', fill: { color: GREEN } });

slide.addText('了解更多优居虾能力？欢迎交流！', { x: '15%', y: '40%', cx: '70%', cy: '6.67%', font_size: 18, color: MID_GRAY, align: 'center' });

slide.addShape('roundRect', { x: '26.25%', y: '50.67%', cx: '47.5%', cy: '26.67%', fill: { color: LIGHT_GREEN } });

const contacts = [
    '📍 出品方：优居集团 · 效率改革部',
    '🦐 产品名称：优居虾 AI 智能体',
    '💬 交互平台：企业微信',
    '📧 联系我们：欢迎扫码 / 面谈咨询',
];
contacts.forEach((item, i) => {
    slide.addText(item, { x: '30%', y: `${53.33 + i * 5.33}%`, cx: '40%', cy: '4%', font_size: 14, color: DARK_GRAY, align: 'center' });
});

// ==================== 保存 ====================
const output = path.join(process.env.HOME, '.openclaw/workspace', '优居虾AI效率革命_面向房产中介同行.pptx');
const outStream = fs.createWriteStream(output);
outStream.on('error', (err) => { console.error('Write error:', err); });
outStream.on('finish', () => {
    const stats = fs.statSync(output);
    console.log(`Saved to: ${output}`);
    console.log(`File size: ${stats.size} bytes`);
});
pptx.generate(outStream);
