const pptxgen = require("pptxgenjs");
const React = require("react");
const ReactDOMServer = require("react-dom/server");
const sharp = require("sharp");

// Icon helpers
const {
  FaRobot, FaChartLine, FaTasks, FaCalendarCheck, FaBell,
  FaTable, FaFileAlt, FaCogs, FaUsers, FaShieldAlt,
  FaCheckCircle, FaTimesCircle, FaClock, FaBrain, FaRocket,
  FaBuilding, FaSearch, FaPaperPlane, FaHeart, FaStar
} = require("react-icons/fa");

function renderIconSvg(IconComponent, color = "#000000", size = 256) {
  return ReactDOMServer.renderToStaticMarkup(
    React.createElement(IconComponent, { color, size: String(size) })
  );
}

async function iconToBase64Png(IconComponent, color, size = 256) {
  const svg = renderIconSvg(IconComponent, color, size);
  const pngBuffer = await sharp(Buffer.from(svg)).png().toBuffer();
  return "image/png;base64," + pngBuffer.toString("base64");
}

// Color palette
const C = {
  dark: "1a1a2e", navy: "16213e", teal: "0D9488", tealLight: "14B8A6",
  tealMint: "5EEAD4", white: "FFFFFF", lightBg: "F8FAFC",
  darkText: "1E293B", muted: "64748B", cardBg: "FFFFFF",
  red: "EF4444", green: "10B981", gold: "F59E0B",
  purple: "8B5CF6", blue: "3B82F6"
};

// Shape factories (to avoid object mutation bug)
const mkShadow = () => ({ type: "outer", blur: 8, offset: 3, angle: 135, color: "000000", opacity: 0.12 });
const mkCard = () => ({ fill: { color: C.cardBg }, shadow: mkShadow(), rectRadius: 0.08 });
const mkIconCircle = (color) => ({ fill: { color }, shapeType: "oval" });
const mkAccent = (color) => ({ fill: { color }, rectRadius: 0 });

async function createPresentation() {
  const pres = new pptxgen();
  pres.layout = "LAYOUT_16x9";
  pres.author = "优居集团";
  pres.title = "当一个AI住进门店——WorkBuddy实战分享";

  // Pre-generate all icons
  const icons = {};
  for (const [name, comp] of Object.entries({
    robot: FaRobot, chart: FaChartLine, tasks: FaTasks, calendar: FaCalendarCheck,
    bell: FaBell, table: FaTable, file: FaFileAlt, cogs: FaCogs, users: FaUsers,
    shield: FaShieldAlt, check: FaCheckCircle, times: FaTimesCircle, clock: FaClock,
    brain: FaBrain, rocket: FaRocket, building: FaBuilding, search: FaSearch,
    paper: FaPaperPlane, heart: FaHeart, star: FaStar
  })) {
    icons[name] = await iconToBase64Png(comp, C.white, 256);
    icons[name + "_teal"] = await iconToBase64Png(comp, C.teal, 256);
    icons[name + "_red"] = await iconToBase64Png(comp, C.red, 256);
    icons[name + "_green"] = await iconToBase64Png(comp, C.green, 256);
    icons[name + "_muted"] = await iconToBase64Png(comp, C.muted, 256);
  }

  // Download generated images
  const https = require("https");
  const fs = require("fs");
  async function downloadImage(url, path) {
    return new Promise((resolve, reject) => {
      https.get(url, (res) => {
        const ws = fs.createWriteStream(path);
        res.pipe(ws);
        ws.on("finish", () => resolve(path));
      }).on("error", reject);
    });
  }

  await downloadImage("https://html2png.dev/api/blob/0oBEuGIBX-mmWWb_2K161Cht_0fjw5plHXCsiB3wDSs.png", "/tmp/cover_bg.png");
  await downloadImage("https://html2png.dev/api/blob/XEbIKcAM8kHmhr-1czsHg7QSTgCvbyqTXciGze1t700.png", "/tmp/comparison.png");

  // ===== SLIDE 1: COVER =====
  {
    const s = pres.addSlide();
    s.background = { color: C.dark };
    // Top accent bar
    s.addShape("rect", { x: 0, y: 0, w: 10, h: 0.06, fill: { color: C.teal } });
    // Central icon circle
    s.addShape("oval", { x: 4.3, y: 0.8, w: 1.4, h: 1.4, fill: { color: C.teal }, transparency: 20 });
    s.addImage({ data: icons.robot, x: 4.55, y: 1.05, w: 0.9, h: 0.9 });
    // Title
    s.addText("当一个AI住进门店", {
      x: 1, y: 2.5, w: 8, h: 0.8, fontSize: 36, fontFace: "Microsoft YaHei",
      color: C.white, bold: true, align: "center"
    });
    s.addText("—— WorkBuddy 房产中介门店提效实战分享", {
      x: 1, y: 3.3, w: 8, h: 0.6, fontSize: 18, fontFace: "Microsoft YaHei",
      color: C.tealMint, align: "center"
    });
    // Divider line
    s.addShape("rect", { x: 4, y: 4.1, w: 2, h: 0.03, fill: { color: C.teal } });
    // Bottom info
    s.addText("优居集团 · 2026年6月", {
      x: 1, y: 4.4, w: 8, h: 0.4, fontSize: 14, fontFace: "Microsoft YaHei",
      color: C.muted, align: "center"
    });
    // Bottom accent bar
    s.addShape("rect", { x: 0, y: 5.565, w: 10, h: 0.06, fill: { color: C.teal } });
  }

  // ===== SLIDE 2: 目录 =====
  {
    const s = pres.addSlide();
    s.background = { color: C.lightBg };
    s.addShape("rect", { x: 0, y: 0, w: 10, h: 0.8, fill: { color: C.dark } });
    s.addShape("rect", { x: 0, y: 0.75, w: 10, h: 0.05, fill: { color: C.teal } });
    s.addText("目  录", {
      x: 0.5, y: 0.1, w: 5, h: 0.6, fontSize: 28, fontFace: "Microsoft YaHei",
      color: C.white, bold: true
    });

    const chapters = [
      { num: "01", title: "认识 WorkBuddy", desc: "AI智能体，住在企微里的数字同事", icon: icons.robot },
      { num: "02", title: "核心能力全景图", desc: "七大提效场景，覆盖门店日常", icon: icons.chart },
      { num: "03", title: "场景实战演示", desc: "店东/经纪人/门店运营三大视角", icon: icons.tasks },
      { num: "04", title: "效率对比总结", desc: "每天省1-2小时，会发微信就会用", icon: icons.rocket },
    ];

    const colors = [C.teal, C.blue, C.purple, C.gold];
    chapters.forEach((ch, i) => {
      const y = 1.2 + i * 1.05;
      // Number circle
      s.addShape("oval", { x: 0.7, y: y + 0.15, w: 0.55, h: 0.55, fill: { color: colors[i] } });
      s.addText(ch.num, {
        x: 0.7, y: y + 0.15, w: 0.55, h: 0.55, fontSize: 16, fontFace: "Arial",
        color: C.white, bold: true, align: "center", valign: "middle"
      });
      // Title
      s.addText(ch.title, {
        x: 1.5, y: y + 0.05, w: 4, h: 0.4, fontSize: 18, fontFace: "Microsoft YaHei",
        color: C.darkText, bold: true
      });
      // Description
      s.addText(ch.desc, {
        x: 1.5, y: y + 0.45, w: 5, h: 0.3, fontSize: 12, fontFace: "Microsoft YaHei",
        color: C.muted
      });
      // Right side icon
      s.addImage({ data: ch.icon, x: 8.5, y: y + 0.1, w: 0.7, h: 0.7 });
      // Divider
      if (i < 3) {
        s.addShape("rect", { x: 1.5, y: y + 0.95, w: 7.5, h: 0.01, fill: { color: "E2E8F0" } });
      }
    });
  }

  // ===== SLIDE 3: 认识 WorkBuddy =====
  {
    const s = pres.addSlide();
    s.background = { color: C.lightBg };
    s.addShape("rect", { x: 0, y: 0, w: 10, h: 0.8, fill: { color: C.dark } });
    s.addShape("rect", { x: 0, y: 0.75, w: 10, h: 0.05, fill: { color: C.teal } });
    s.addText("认识 WorkBuddy", {
      x: 0.5, y: 0.1, w: 6, h: 0.6, fontSize: 28, fontFace: "Microsoft YaHei",
      color: C.white, bold: true
    });

    // Left side - 3 feature cards
    const features = [
      { icon: icons.robot, title: "AI 智能体", desc: "不是APP，是住在企业微信里的\n数字同事，随叫随到" },
      { icon: icons.search, title: "零门槛交互", desc: "不用下载、不用登录、不用培训\n打开企微就能对话" },
      { icon: icons.clock, title: "7×24 在线", desc: "全天候值守，自动执行任务\n不休息、不请假、不遗漏" },
    ];

    features.forEach((f, i) => {
      const y = 1.1 + i * 1.45;
      // Card background
      s.addShape("rect", { x: 0.5, y: y, w: 5.2, h: 1.2, fill: { color: C.cardBg }, shadow: mkShadow() });
      // Left accent bar
      s.addShape("rect", { x: 0.5, y: y, w: 0.06, h: 1.2, fill: { color: C.teal } });
      // Icon circle
      s.addShape("oval", { x: 0.75, y: y + 0.2, w: 0.6, h: 0.6, fill: { color: C.teal } });
      s.addImage({ data: f.icon, x: 0.85, y: y + 0.3, w: 0.4, h: 0.4 });
      // Title
      s.addText(f.title, {
        x: 1.6, y: y + 0.1, w: 3.8, h: 0.35, fontSize: 16, fontFace: "Microsoft YaHei",
        color: C.darkText, bold: true
      });
      // Description
      s.addText(f.desc, {
        x: 1.6, y: y + 0.5, w: 3.8, h: 0.6, fontSize: 12, fontFace: "Microsoft YaHei",
        color: C.muted
      });
    });

    // Right side - big visual statement
    s.addShape("rect", { x: 6.2, y: 1.1, w: 3.4, h: 4.2, fill: { color: C.dark } });
    s.addText("会发微信", {
      x: 6.5, y: 1.8, w: 2.8, h: 0.7, fontSize: 32, fontFace: "Microsoft YaHei",
      color: C.white, bold: true, align: "center"
    });
    s.addText("就 会 用", {
      x: 6.5, y: 2.6, w: 2.8, h: 0.7, fontSize: 32, fontFace: "Microsoft YaHei",
      color: C.tealMint, bold: true, align: "center"
    });
    s.addShape("rect", { x: 7.3, y: 3.5, w: 1.4, h: 0.03, fill: { color: C.teal } });
    s.addText("零学习成本", {
      x: 6.5, y: 3.8, w: 2.8, h: 0.5, fontSize: 16, fontFace: "Microsoft YaHei",
      color: C.muted, align: "center"
    });
    s.addText("不用写代码\n不用IT团队\n不用买服务器", {
      x: 6.5, y: 4.4, w: 2.8, h: 1, fontSize: 13, fontFace: "Microsoft YaHei",
      color: "94A3B8", align: "center"
    });
  }

  // ===== SLIDE 4: 对比图 =====
  {
    const s = pres.addSlide();
    s.background = { color: C.lightBg };
    s.addShape("rect", { x: 0, y: 0, w: 10, h: 0.8, fill: { color: C.dark } });
    s.addShape("rect", { x: 0, y: 0.75, w: 10, h: 0.05, fill: { color: C.teal } });
    s.addText("传统方式 vs WorkBuddy", {
      x: 0.5, y: 0.1, w: 6, h: 0.6, fontSize: 28, fontFace: "Microsoft YaHei",
      color: C.white, bold: true
    });

    // Embed comparison image
    s.addImage({ path: "/tmp/comparison.png", x: 0.5, y: 1.0, w: 9, h: 4.2 });
  }

  // ===== SLIDE 5: 核心能力全景图 =====
  {
    const s = pres.addSlide();
    s.background = { color: C.lightBg };
    s.addShape("rect", { x: 0, y: 0, w: 10, h: 0.8, fill: { color: C.dark } });
    s.addShape("rect", { x: 0, y: 0.75, w: 10, h: 0.05, fill: { color: C.teal } });
    s.addText("核心能力全景图", {
      x: 0.5, y: 0.1, w: 6, h: 0.6, fontSize: 28, fontFace: "Microsoft YaHei",
      color: C.white, bold: true
    });

    const capabilities = [
      { icon: icons.chart, title: "数据查询", desc: "一句话出报表", color: C.teal },
      { icon: icons.tasks, title: "任务管理", desc: "创建/跟进/提醒", color: C.blue },
      { icon: icons.calendar, title: "会议安排", desc: "查闲忙+约会议", color: C.purple },
      { icon: icons.bell, title: "消息通知", desc: "文本/图片/卡片", color: C.gold },
      { icon: icons.table, title: "智能表格", desc: "自动建表/填数据", color: C.red },
      { icon: icons.file, title: "文档管理", desc: "读取/创建/编辑", color: C.green },
      { icon: icons.cogs, title: "自动化任务", desc: "定时执行+推送", color: C.teal },
    ];

    // 2x4 grid (last row has 3 centered)
    const grid = [
      [0, 1, 2, 3],
      [4, 5, 6, -1]
    ];

    grid.forEach((row, ri) => {
      row.forEach((ci, coli) => {
        if (ci === -1) return;
        const cap = capabilities[ci];
        const x = 0.7 + coli * 2.4;
        const y = 1.1 + ri * 2.1;

        // Card
        s.addShape("rect", { x: x, y: y, w: 2.15, h: 1.8, fill: { color: C.cardBg }, shadow: mkShadow() });
        // Top color bar
        s.addShape("rect", { x: x, y: y, w: 2.15, h: 0.06, fill: { color: cap.color } });
        // Icon circle
        s.addShape("oval", { x: x + 0.77, y: y + 0.2, w: 0.6, h: 0.6, fill: { color: cap.color } });
        s.addImage({ data: cap.icon, x: x + 0.87, y: y + 0.3, w: 0.4, h: 0.4 });
        // Title
        s.addText(cap.title, {
          x: x + 0.1, y: y + 0.9, w: 1.95, h: 0.35, fontSize: 16, fontFace: "Microsoft YaHei",
          color: C.darkText, bold: true, align: "center"
        });
        // Description
        s.addText(cap.desc, {
          x: x + 0.1, y: y + 1.25, w: 1.95, h: 0.3, fontSize: 12, fontFace: "Microsoft YaHei",
          color: C.muted, align: "center"
        });
      });
    });
  }

  // ===== SLIDE 6: 能力一 数据查询 =====
  {
    const s = pres.addSlide();
    s.background = { color: C.lightBg };
    s.addShape("rect", { x: 0, y: 0, w: 10, h: 0.8, fill: { color: C.dark } });
    s.addShape("rect", { x: 0, y: 0.75, w: 10, h: 0.05, fill: { color: C.teal } });
    s.addText("能力一：数据查询与报表导出", {
      x: 0.5, y: 0.1, w: 8, h: 0.6, fontSize: 28, fontFace: "Microsoft YaHei",
      color: C.white, bold: true
    });

    // Left: scenario
    s.addText("💬 场景演示", {
      x: 0.5, y: 1.1, w: 3, h: 0.4, fontSize: 18, fontFace: "Microsoft YaHei",
      color: C.teal, bold: true
    });
    // Chat bubble - user
    s.addShape("rect", { x: 0.5, y: 1.6, w: 5, h: 0.55, fill: { color: C.teal }, rectRadius: 0.08 });
    s.addText("帮我查一下北京截止昨天的二手签单量", {
      x: 0.7, y: 1.6, w: 4.6, h: 0.55, fontSize: 14, fontFace: "Microsoft YaHei",
      color: C.white, valign: "middle", margin: [0, 0, 0, 12]
    });
    // Chat bubble - AI
    s.addShape("rect", { x: 0.5, y: 2.3, w: 5, h: 1.0, fill: { color: C.cardBg }, shadow: mkShadow() });
    s.addText("北京 6月1-15日 二手签单量：\n• 合计：27单  |  买卖：27单  |  代办：0单", {
      x: 0.7, y: 2.3, w: 4.6, h: 1.0, fontSize: 13, fontFace: "Microsoft YaHei",
      color: C.darkText, valign: "middle", margin: [0, 0, 0, 12]
    });

    // Right: before/after
    s.addShape("rect", { x: 6.2, y: 1.1, w: 3.4, h: 2.2, fill: { color: "FEF2F2" } });
    s.addText("过去", { x: 6.5, y: 1.15, w: 2.8, h: 0.35, fontSize: 16, fontFace: "Microsoft YaHei", color: C.red, bold: true });
    s.addText("找数据员 → 导数据 → 做表\n至少半天", { x: 6.5, y: 1.55, w: 2.8, h: 0.7, fontSize: 13, fontFace: "Microsoft YaHei", color: C.muted });

    s.addShape("rect", { x: 6.2, y: 3.6, w: 3.4, h: 2.2, fill: { color: "F0FDF4" } });
    s.addText("现在", { x: 6.5, y: 3.65, w: 2.8, h: 0.35, fontSize: 16, fontFace: "Microsoft YaHei", color: C.green, bold: true });
    s.addText("一句话对话，1分钟出结果\n支持18大场景数据导出", { x: 6.5, y: 4.05, w: 2.8, h: 0.7, fontSize: 13, fontFace: "Microsoft YaHei", color: C.muted });

    // Time comparison bar
    s.addText("半天", { x: 6.5, y: 3.25, w: 1.2, h: 0.3, fontSize: 11, fontFace: "Microsoft YaHei", color: C.red, align: "center" });
    s.addShape("rect", { x: 7.7, y: 3.3, w: 1.6, h: 0.2, fill: { color: C.red } });
    s.addText("→", { x: 9.3, y: 3.25, w: 0.3, h: 0.3, fontSize: 14, fontFace: "Microsoft YaHei", color: C.teal, align: "center" });
    s.addText("1分钟", { x: 6.5, y: 5.0, w: 1.2, h: 0.3, fontSize: 11, fontFace: "Microsoft YaHei", color: C.green, align: "center" });
    s.addShape("rect", { x: 7.7, y: 5.05, w: 0.15, h: 0.2, fill: { color: C.green } });
  }

  // ===== SLIDE 7: 能力二 任务管理 =====
  {
    const s = pres.addSlide();
    s.background = { color: C.lightBg };
    s.addShape("rect", { x: 0, y: 0, w: 10, h: 0.8, fill: { color: C.dark } });
    s.addShape("rect", { x: 0, y: 0.75, w: 10, h: 0.05, fill: { color: C.teal } });
    s.addText("能力二：任务创建与跟进", {
      x: 0.5, y: 0.1, w: 8, h: 0.6, fontSize: 28, fontFace: "Microsoft YaHei",
      color: C.white, bold: true
    });

    // Task flow visualization
    s.addText("任务流转", { x: 0.5, y: 1.1, w: 3, h: 0.4, fontSize: 18, fontFace: "Microsoft YaHei", color: C.teal, bold: true });

    const steps = [
      { icon: icons.paper, title: "创建待办", desc: "一句话创建任务\n指定执行人和截止时间", color: C.teal },
      { icon: icons.clock, title: "到期提醒", desc: "自动提醒执行人\n不再靠人催", color: C.blue },
      { icon: icons.check, title: "完成确认", desc: "执行人标记完成\n自动更新状态", color: C.green },
      { icon: icons.chart, title: "进度汇总", desc: "随时查询完成情况\n谁做了谁没做一目了然", color: C.purple },
    ];

    steps.forEach((step, i) => {
      const x = 0.5 + i * 2.35;
      const y = 1.7;
      // Card
      s.addShape("rect", { x: x, y: y, w: 2.1, h: 2.0, fill: { color: C.cardBg }, shadow: mkShadow() });
      // Top color bar
      s.addShape("rect", { x: x, y: y, w: 2.1, h: 0.06, fill: { color: step.color } });
      // Step number
      s.addShape("oval", { x: x + 0.75, y: y + 0.15, w: 0.6, h: 0.6, fill: { color: step.color } });
      s.addText(String(i + 1), {
        x: x + 0.75, y: y + 0.15, w: 0.6, h: 0.6, fontSize: 18, fontFace: "Arial",
        color: C.white, bold: true, align: "center", valign: "middle"
      });
      // Title
      s.addText(step.title, {
        x: x + 0.1, y: y + 0.85, w: 1.9, h: 0.35, fontSize: 15, fontFace: "Microsoft YaHei",
        color: C.darkText, bold: true, align: "center"
      });
      // Description
      s.addText(step.desc, {
        x: x + 0.1, y: y + 1.2, w: 1.9, h: 0.7, fontSize: 11, fontFace: "Microsoft YaHei",
        color: C.muted, align: "center"
      });
      // Arrow between steps
      if (i < 3) {
        s.addText("→", {
          x: x + 2.1, y: y + 0.7, w: 0.25, h: 0.5, fontSize: 20, fontFace: "Arial",
          color: C.teal, align: "center", valign: "middle"
        });
      }
    });

    // Example commands
    s.addText("📝 典型对话", {
      x: 0.5, y: 4.0, w: 3, h: 0.4, fontSize: 18, fontFace: "Microsoft YaHei", color: C.teal, bold: true
    });
    const examples = [
      "「给王五创建一个待办：明天下午跟进XX小区业主」",
      "「查一下我有哪些未完成的任务」",
      "「提醒我后天回访上个月看房的刘姐」",
    ];
    examples.forEach((ex, i) => {
      s.addText(ex, {
        x: 0.7, y: 4.45 + i * 0.35, w: 8.5, h: 0.35, fontSize: 13, fontFace: "Microsoft YaHei",
        color: C.darkText
      });
    });
  }

  // ===== SLIDE 8: 能力三 会议安排 =====
  {
    const s = pres.addSlide();
    s.background = { color: C.lightBg };
    s.addShape("rect", { x: 0, y: 0, w: 10, h: 0.8, fill: { color: C.dark } });
    s.addShape("rect", { x: 0, y: 0.75, w: 10, h: 0.05, fill: { color: C.teal } });
    s.addText("能力三：会议安排", {
      x: 0.5, y: 0.1, w: 8, h: 0.6, fontSize: 28, fontFace: "Microsoft YaHei",
      color: C.white, bold: true
    });

    // Left: capabilities
    s.addText("会议管理全流程", { x: 0.5, y: 1.1, w: 4, h: 0.4, fontSize: 18, fontFace: "Microsoft YaHei", color: C.teal, bold: true });

    const meetingCaps = [
      { icon: icons.search, title: "查闲忙", desc: "查询多个成员的空闲时段\n自动推荐共同空闲时间" },
      { icon: icons.calendar, title: "创建会议", desc: "设置标题、时间、地点\n添加参与人和提醒" },
      { icon: icons.tasks, title: "管理会议", desc: "修改成员、取消会议\n更新会议信息" },
      { icon: icons.bell, title: "提醒通知", desc: "会前自动提醒参与人\n不再有人忘记参会" },
    ];

    meetingCaps.forEach((cap, i) => {
      const y = 1.6 + i * 0.95;
      s.addShape("rect", { x: 0.5, y: y, w: 5.0, h: 0.8, fill: { color: C.cardBg }, shadow: mkShadow() });
      s.addShape("oval", { x: 0.7, y: y + 0.15, w: 0.5, h: 0.5, fill: { color: C.teal } });
      s.addImage({ data: cap.icon, x: 0.8, y: y + 0.25, w: 0.3, h: 0.3 });
      s.addText(cap.title, {
        x: 1.4, y: y + 0.05, w: 1.5, h: 0.3, fontSize: 14, fontFace: "Microsoft YaHei",
        color: C.darkText, bold: true
      });
      s.addText(cap.desc, {
        x: 1.4, y: y + 0.35, w: 3.8, h: 0.4, fontSize: 11, fontFace: "Microsoft YaHei",
        color: C.muted
      });
    });

    // Right: example
    s.addShape("rect", { x: 6.2, y: 1.1, w: 3.4, h: 4.2, fill: { color: C.dark } });
    s.addText("💬 典型对话", {
      x: 6.5, y: 1.3, w: 2.8, h: 0.4, fontSize: 16, fontFace: "Microsoft YaHei",
      color: C.tealMint, bold: true
    });
    const meetingExamples = [
      "「帮我查一下明天下午谁有空」",
      "「安排一个周四上午10点的团队会议」",
      "「取消那个周五的会议」",
      "「添加李四到会议参与人」",
      "「约业主赵总周三下午面谈」",
    ];
    meetingExamples.forEach((ex, i) => {
      s.addText(ex, {
        x: 6.5, y: 1.85 + i * 0.6, w: 2.8, h: 0.5, fontSize: 12, fontFace: "Microsoft YaHei",
        color: "E2E8F0"
      });
      if (i < 4) {
        s.addShape("rect", { x: 6.5, y: 2.3 + i * 0.6, w: 2.8, h: 0.01, fill: { color: "334155" } });
      }
    });
  }

  // ===== SLIDE 9: 能力四 消息通知 =====
  {
    const s = pres.addSlide();
    s.background = { color: C.lightBg };
    s.addShape("rect", { x: 0, y: 0, w: 10, h: 0.8, fill: { color: C.dark } });
    s.addShape("rect", { x: 0, y: 0.75, w: 10, h: 0.05, fill: { color: C.teal } });
    s.addText("能力四：消息通知", {
      x: 0.5, y: 0.1, w: 8, h: 0.6, fontSize: 28, fontFace: "Microsoft YaHei",
      color: C.white, bold: true
    });

    // Message types grid
    const msgTypes = [
      { icon: icons.paper, title: "文本消息", desc: "直接发送通知、提醒、公告", color: C.teal },
      { icon: icons.star, title: "图片消息", desc: "发送数据截图、宣传图、喜报", color: C.blue },
      { icon: icons.file, title: "文件消息", desc: "发送报表、合同、文档", color: C.purple },
      { icon: icons.tasks, title: "模板卡片", desc: "投票、方案选择、确认通知\n支持交互按钮", color: C.gold },
    ];

    msgTypes.forEach((mt, i) => {
      const col = i % 2;
      const row = Math.floor(i / 2);
      const x = 0.5 + col * 4.8;
      const y = 1.2 + row * 2.0;

      s.addShape("rect", { x: x, y: y, w: 4.5, h: 1.7, fill: { color: C.cardBg }, shadow: mkShadow() });
      s.addShape("rect", { x: x, y: y, w: 0.06, h: 1.7, fill: { color: mt.color } });
      s.addShape("oval", { x: x + 0.3, y: y + 0.3, w: 0.6, h: 0.6, fill: { color: mt.color } });
      s.addImage({ data: mt.icon, x: x + 0.4, y: y + 0.4, w: 0.4, h: 0.4 });
      s.addText(mt.title, {
        x: x + 1.1, y: y + 0.2, w: 3, h: 0.35, fontSize: 16, fontFace: "Microsoft YaHei",
        color: C.darkText, bold: true
      });
      s.addText(mt.desc, {
        x: x + 1.1, y: y + 0.6, w: 3, h: 0.8, fontSize: 12, fontFace: "Microsoft YaHei",
        color: C.muted
      });
    });

    // Example
    s.addShape("rect", { x: 0.5, y: 5.1, w: 9, h: 0.4, fill: { color: C.teal } });
    s.addText("💬 「把这条通知发给全店所有人」→ 一键触达，已读未读一目了然", {
      x: 0.7, y: 5.1, w: 8.6, h: 0.4, fontSize: 13, fontFace: "Microsoft YaHei",
      color: C.white, valign: "middle", margin: [0, 0, 0, 12]
    });
  }

  // ===== SLIDE 10: 能力五 智能表格 =====
  {
    const s = pres.addSlide();
    s.background = { color: C.lightBg };
    s.addShape("rect", { x: 0, y: 0, w: 10, h: 0.8, fill: { color: C.dark } });
    s.addShape("rect", { x: 0, y: 0.75, w: 10, h: 0.05, fill: { color: C.teal } });
    s.addText("能力五：智能表格管理", {
      x: 0.5, y: 0.1, w: 8, h: 0.6, fontSize: 28, fontFace: "Microsoft YaHei",
      color: C.white, bold: true
    });

    // Table capabilities
    const tableCaps = [
      { icon: icons.table, title: "自动建表", desc: "一句话创建智能表格\n自动配置字段结构和视图", color: C.teal },
      { icon: icons.tasks, title: "数据写入", desc: "自动添加/更新/删除记录\n告别手动填表", color: C.blue },
      { icon: icons.search, title: "多视图切换", desc: "表格视图、看板视图\n表单视图、甘特图", color: C.purple },
      { icon: icons.users, title: "协作共享", desc: "自动设置管理员权限\n团队成员实时协作", color: C.gold },
    ];

    tableCaps.forEach((cap, i) => {
      const x = 0.5 + (i % 4) * 2.35;
      const y = 1.2;
      s.addShape("rect", { x: x, y: y, w: 2.1, h: 1.8, fill: { color: C.cardBg }, shadow: mkShadow() });
      s.addShape("rect", { x: x, y: y, w: 2.1, h: 0.06, fill: { color: cap.color } });
      s.addShape("oval", { x: x + 0.75, y: y + 0.2, w: 0.6, h: 0.6, fill: { color: cap.color } });
      s.addImage({ data: cap.icon, x: x + 0.85, y: y + 0.3, w: 0.4, h: 0.4 });
      s.addText(cap.title, {
        x: x + 0.1, y: y + 0.9, w: 1.9, h: 0.35, fontSize: 15, fontFace: "Microsoft YaHei",
        color: C.darkText, bold: true, align: "center"
      });
      s.addText(cap.desc, {
        x: x + 0.1, y: y + 1.25, w: 1.9, h: 0.5, fontSize: 11, fontFace: "Microsoft YaHei",
        color: C.muted, align: "center"
      });
    });

    // Example table
    s.addText("📊 已创建的表格示例", {
      x: 0.5, y: 3.3, w: 4, h: 0.4, fontSize: 16, fontFace: "Microsoft YaHei", color: C.teal, bold: true
    });

    s.addTable([
      [
        { text: "表格名称", options: { fill: { color: C.teal }, color: C.white, bold: true, fontSize: 12, fontFace: "Microsoft YaHei" } },
        { text: "用途", options: { fill: { color: C.teal }, color: C.white, bold: true, fontSize: 12, fontFace: "Microsoft YaHei" } },
        { text: "管理员", options: { fill: { color: C.teal }, color: C.white, bold: true, fontSize: 12, fontFace: "Microsoft YaHei" } },
      ],
      [
        { text: "智能表格对应表", options: { fontSize: 11, fontFace: "Microsoft YaHei" } },
        { text: "记录所有创建的表格信息", options: { fontSize: 11, fontFace: "Microsoft YaHei" } },
        { text: "ranqirong", options: { fontSize: 11, fontFace: "Microsoft YaHei" } },
      ],
      [
        { text: "业务策略一张表", options: { fontSize: 11, fontFace: "Microsoft YaHei" } },
        { text: "统一管理业务策略文档", options: { fontSize: 11, fontFace: "Microsoft YaHei" } },
        { text: "ranqirong", options: { fontSize: 11, fontFace: "Microsoft YaHei" } },
      ],
      [
        { text: "重庆战区数据汇报", options: { fontSize: 11, fontFace: "Microsoft YaHei" } },
        { text: "战区数据自动汇报", options: { fontSize: 11, fontFace: "Microsoft YaHei" } },
        { text: "多人协作", options: { fontSize: 11, fontFace: "Microsoft YaHei" } },
      ],
    ], {
      x: 0.5, y: 3.8, w: 9, colW: [3, 4, 2],
      border: { pt: 0.5, color: "E2E8F0" },
      rowH: [0.35, 0.35, 0.35, 0.35],
      fill: { color: C.cardBg },
    });

    // Example command
    s.addShape("rect", { x: 0.5, y: 5.2, w: 9, h: 0.35, fill: { color: C.dark } });
    s.addText("💬 「帮我建一个客户跟进表，包含姓名、电话、意向房源、跟进状态」", {
      x: 0.7, y: 5.2, w: 8.6, h: 0.35, fontSize: 12, fontFace: "Microsoft YaHei",
      color: C.tealMint, valign: "middle", margin: [0, 0, 0, 12]
    });
  }

  // ===== SLIDE 11: 能力六 文档管理 =====
  {
    const s = pres.addSlide();
    s.background = { color: C.lightBg };
    s.addShape("rect", { x: 0, y: 0, w: 10, h: 0.8, fill: { color: C.dark } });
    s.addShape("rect", { x: 0, y: 0.75, w: 10, h: 0.05, fill: { color: C.teal } });
    s.addText("能力六：文档管理", {
      x: 0.5, y: 0.1, w: 8, h: 0.6, fontSize: 28, fontFace: "Microsoft YaHei",
      color: C.white, bold: true
    });

    const docCaps = [
      { icon: icons.search, title: "读取文档", desc: "自动读取腾讯文档/企微文档内容\n以Markdown格式导出", color: C.teal },
      { icon: icons.paper, title: "创建文档", desc: "一句话创建新文档\n自动设置标题和格式", color: C.blue },
      { icon: icons.tasks, title: "编辑文档", desc: "用Markdown覆写文档内容\n支持智能表格操作", color: C.purple },
      { icon: icons.file, title: "文档处理", desc: "PDF/DOCX/PPTX读取分析\n合同文件自动解析", color: C.gold },
    ];

    docCaps.forEach((cap, i) => {
      const x = 0.5 + i * 2.35;
      const y = 1.2;
      s.addShape("rect", { x: x, y: y, w: 2.1, h: 1.8, fill: { color: C.cardBg }, shadow: mkShadow() });
      s.addShape("rect", { x: x, y: y, w: 2.1, h: 0.06, fill: { color: cap.color } });
      s.addShape("oval", { x: x + 0.75, y: y + 0.2, w: 0.6, h: 0.6, fill: { color: cap.color } });
      s.addImage({ data: cap.icon, x: x + 0.85, y: y + 0.3, w: 0.4, h: 0.4 });
      s.addText(cap.title, {
        x: x + 0.1, y: y + 0.9, w: 1.9, h: 0.35, fontSize: 15, fontFace: "Microsoft YaHei",
        color: C.darkText, bold: true, align: "center"
      });
      s.addText(cap.desc, {
        x: x + 0.1, y: y + 1.25, w: 1.9, h: 0.5, fontSize: 11, fontFace: "Microsoft YaHei",
        color: C.muted, align: "center"
      });
    });

    // Bottom examples
    const docExamples = [
      "💬 「帮我看看这份业务策略文档写了什么」",
      "💬 「把这份文件内容整理成新文档」",
      "💬 「帮我查看这份合同的关键条款」",
    ];
    docExamples.forEach((ex, i) => {
      s.addText(ex, {
        x: 0.7, y: 3.4 + i * 0.45, w: 8.5, h: 0.4, fontSize: 13, fontFace: "Microsoft YaHei",
        color: C.darkText
      });
    });

    // File format badges
    s.addText("支持格式", { x: 0.5, y: 4.6, w: 2, h: 0.3, fontSize: 14, fontFace: "Microsoft YaHei", color: C.teal, bold: true });
    const formats = ["PDF", "DOCX", "PPTX", "XLSX", "腾讯文档", "企微智能表格"];
    formats.forEach((fmt, i) => {
      const x = 2.3 + i * 1.2;
      s.addShape("rect", { x: x, y: 4.55, w: 1, h: 0.35, fill: { color: C.teal }, rectRadius: 0.06 });
      s.addText(fmt, {
        x: x, y: 4.55, w: 1, h: 0.35, fontSize: 11, fontFace: "Microsoft YaHei",
        color: C.white, align: "center", valign: "middle"
      });
    });
  }

  // ===== SLIDE 12: 能力七 自动化任务 =====
  {
    const s = pres.addSlide();
    s.background = { color: C.lightBg };
    s.addShape("rect", { x: 0, y: 0, w: 10, h: 0.8, fill: { color: C.dark } });
    s.addShape("rect", { x: 0, y: 0.75, w: 10, h: 0.05, fill: { color: C.teal } });
    s.addText("能力七：自动化任务", {
      x: 0.5, y: 0.1, w: 8, h: 0.6, fontSize: 28, fontFace: "Microsoft YaHei",
      color: C.white, bold: true
    });

    // Already running tasks
    s.addText("已经在跑的定时任务", {
      x: 0.5, y: 1.1, w: 4, h: 0.4, fontSize: 18, fontFace: "Microsoft YaHei", color: C.teal, bold: true
    });

    const tasks = [
      { time: "07:00", icon: icons.rocket, title: "早安推送", desc: "自动发送激励语+业务图到业务群", color: C.gold },
      { time: "08:00", icon: icons.table, title: "招商合同同步", desc: "7303条数据，39秒自动同步完成", color: C.blue },
      { time: "22:10", icon: icons.chart, title: "GERD智能日报", desc: "自动汇总8人日报并推送到企微群", color: C.teal },
      { time: "00:00", icon: icons.file, title: "聊天记录归档", desc: "自动归档每日关键信息到记忆库", color: C.purple },
    ];

    tasks.forEach((task, i) => {
      const y = 1.6 + i * 0.9;
      // Time badge
      s.addShape("rect", { x: 0.5, y: y, w: 1.2, h: 0.65, fill: { color: C.dark } });
      s.addText(task.time, {
        x: 0.5, y: y, w: 1.2, h: 0.65, fontSize: 14, fontFace: "Arial",
        color: C.tealMint, bold: true, align: "center", valign: "middle"
      });
      // Arrow
      s.addText("→", { x: 1.75, y: y + 0.1, w: 0.3, h: 0.45, fontSize: 20, fontFace: "Arial", color: C.teal, align: "center", valign: "middle" });
      // Icon circle
      s.addShape("oval", { x: 2.1, y: y + 0.07, w: 0.5, h: 0.5, fill: { color: task.color } });
      s.addImage({ data: task.icon, x: 2.2, y: y + 0.17, w: 0.3, h: 0.3 });
      // Title
      s.addText(task.title, {
        x: 2.8, y: y + 0.02, w: 2, h: 0.3, fontSize: 14, fontFace: "Microsoft YaHei",
        color: C.darkText, bold: true
      });
      // Description
      s.addText(task.desc, {
        x: 2.8, y: y + 0.32, w: 5, h: 0.3, fontSize: 11, fontFace: "Microsoft YaHei",
        color: C.muted
      });
      // Status dot
      s.addShape("oval", { x: 8.8, y: y + 0.2, w: 0.2, h: 0.2, fill: { color: C.green } });
      s.addText("运行中", {
        x: 9.05, y: y + 0.18, w: 0.7, h: 0.25, fontSize: 10, fontFace: "Microsoft YaHei",
        color: C.green
      });
    });

    // Bottom: can add
    s.addShape("rect", { x: 0.5, y: 5.2, w: 9, h: 0.35, fill: { color: "FEF3C7" } });
    s.addText("💡 还可以加：「每天早上9点给我发一份昨日门店数据」「每周五自动生成本周工作总结」", {
      x: 0.7, y: 5.2, w: 8.6, h: 0.35, fontSize: 12, fontFace: "Microsoft YaHei",
      color: "92400E", valign: "middle", margin: [0, 0, 0, 12]
    });
  }

  // ===== SLIDE 13: 单门店提效总结 =====
  {
    const s = pres.addSlide();
    s.background = { color: C.lightBg };
    s.addShape("rect", { x: 0, y: 0, w: 10, h: 0.8, fill: { color: C.dark } });
    s.addShape("rect", { x: 0, y: 0.75, w: 10, h: 0.05, fill: { color: C.teal } });
    s.addText("单门店每天省多少时间？", {
      x: 0.5, y: 0.1, w: 8, h: 0.6, fontSize: 28, fontFace: "Microsoft YaHei",
      color: C.white, bold: true
    });

    // Store owner card
    s.addShape("rect", { x: 0.5, y: 1.2, w: 4.3, h: 2.5, fill: { color: C.cardBg }, shadow: mkShadow() });
    s.addShape("rect", { x: 0.5, y: 1.2, w: 4.3, h: 0.08, fill: { color: C.teal } });
    s.addShape("oval", { x: 0.8, y: 1.4, w: 0.6, h: 0.6, fill: { color: C.teal } });
    s.addImage({ data: icons.users, x: 0.9, y: 1.5, w: 0.4, h: 0.4 });
    s.addText("店东/店长", {
      x: 1.6, y: 1.4, w: 2, h: 0.35, fontSize: 18, fontFace: "Microsoft YaHei",
      color: C.darkText, bold: true
    });
    s.addText("每天省", {
      x: 1.6, y: 1.8, w: 2, h: 0.3, fontSize: 14, fontFace: "Microsoft YaHei",
      color: C.muted
    });
    s.addText("1-2小时", {
      x: 0.8, y: 2.2, w: 3.7, h: 0.7, fontSize: 42, fontFace: "Arial",
      color: C.teal, bold: true, align: "center"
    });
    s.addText("查数据 · 排班 · 派任务 · 写汇报", {
      x: 0.8, y: 3.1, w: 3.7, h: 0.4, fontSize: 12, fontFace: "Microsoft YaHei",
      color: C.muted, align: "center"
    });

    // Agent card
    s.addShape("rect", { x: 5.2, y: 1.2, w: 4.3, h: 2.5, fill: { color: C.cardBg }, shadow: mkShadow() });
    s.addShape("rect", { x: 5.2, y: 1.2, w: 4.3, h: 0.08, fill: { color: C.blue } });
    s.addShape("oval", { x: 5.5, y: 1.4, w: 0.6, h: 0.6, fill: { color: C.blue } });
    s.addImage({ data: icons.building, x: 5.6, y: 1.5, w: 0.4, h: 0.4 });
    s.addText("经纪人", {
      x: 6.3, y: 1.4, w: 2, h: 0.35, fontSize: 18, fontFace: "Microsoft YaHei",
      color: C.darkText, bold: true
    });
    s.addText("每天省", {
      x: 6.3, y: 1.8, w: 2, h: 0.3, fontSize: 14, fontFace: "Microsoft YaHei",
      color: C.muted
    });
    s.addText("30-60分钟", {
      x: 5.5, y: 2.2, w: 3.7, h: 0.7, fontSize: 36, fontFace: "Arial",
      color: C.blue, bold: true, align: "center"
    });
    s.addText("跟进提醒 · 写文案 · 会议安排", {
      x: 5.5, y: 3.1, w: 3.7, h: 0.4, fontSize: 12, fontFace: "Microsoft YaHei",
      color: C.muted, align: "center"
    });

    // Scenario table
    s.addText("📋 提效场景清单", {
      x: 0.5, y: 4.0, w: 4, h: 0.4, fontSize: 18, fontFace: "Microsoft YaHei", color: C.teal, bold: true
    });

    const scenarios = [
      ["一句话查数据", "任务创建与跟进", "会议安排不再头疼"],
      ["报表自动导出", "客户跟进提醒", "消息通知全店触达"],
      ["门店数据日报", "文档内容读取", "智能表格自动建表"],
      ["合同数据同步", "成交喜报生成", "定时任务全自动"],
    ];

    s.addTable([
      ["店东/店长场景", "经纪人场景", "门店运营场景"].map(t =>
        ({ text: t, options: { fill: { color: C.dark }, color: C.white, bold: true, fontSize: 12, fontFace: "Microsoft YaHei", align: "center" } })
      ),
      ...scenarios.map(row => row.map(cell =>
        ({ text: cell, options: { fontSize: 11, fontFace: "Microsoft YaHei", align: "center" } })
      )),
    ], {
      x: 0.5, y: 4.45, w: 9, colW: [3, 3, 3],
      border: { pt: 0.5, color: "E2E8F0" },
      rowH: [0.3, 0.28, 0.28, 0.28, 0.28],
      fill: { color: C.cardBg },
    });
  }

  // ===== SLIDE 14: 诚实的边界 =====
  {
    const s = pres.addSlide();
    s.background = { color: C.lightBg };
    s.addShape("rect", { x: 0, y: 0, w: 10, h: 0.8, fill: { color: C.dark } });
    s.addShape("rect", { x: 0, y: 0.75, w: 10, h: 0.05, fill: { color: C.teal } });
    s.addText("诚实也是一种能力", {
      x: 0.5, y: 0.1, w: 8, h: 0.6, fontSize: 28, fontFace: "Microsoft YaHei",
      color: C.white, bold: true
    });

    // Left: what we CAN do
    s.addShape("rect", { x: 0.5, y: 1.1, w: 4.3, h: 4.3, fill: { color: "F0FDF4" } });
    s.addText("✅ 能实现的", {
      x: 0.7, y: 1.15, w: 3, h: 0.4, fontSize: 18, fontFace: "Microsoft YaHei",
      color: C.green, bold: true
    });
    const canDo = [
      "数据查询与报表导出",
      "待办任务创建/查询/更新",
      "会议安排与日程管理",
      "消息发送与模板卡片",
      "智能表格自动建表",
      "文档读取/创建/编辑",
      "定时任务自动化",
      "通讯录快速查询",
      "成交喜报自动生成",
    ];
    canDo.forEach((item, i) => {
      s.addText("✓ " + item, {
        x: 0.8, y: 1.6 + i * 0.38, w: 3.8, h: 0.35, fontSize: 13, fontFace: "Microsoft YaHei",
        color: C.darkText
      });
    });

    // Right: what we CAN'T do yet
    s.addShape("rect", { x: 5.2, y: 1.1, w: 4.3, h: 4.3, fill: { color: "FEF2F2" } });
    s.addText("🚧 目前做不到，但未来可期", {
      x: 5.4, y: 1.15, w: 4, h: 0.4, fontSize: 18, fontFace: "Microsoft YaHei",
      color: C.red, bold: true
    });
    const cantDo = [
      { what: "房源实时搜索", how: "对接U+房源API" },
      { what: "周边配套查询", how: "接入地图/POI API" },
      { what: "合同智能解析", how: "对接合同管理系统" },
      { what: "智能排班", how: "接入考勤数据" },
      { what: "客户满意度调查", how: "接入问卷工具" },
    ];
    cantDo.forEach((item, i) => {
      s.addText("✕ " + item.what, {
        x: 5.5, y: 1.6 + i * 0.75, w: 3.8, h: 0.35, fontSize: 13, fontFace: "Microsoft YaHei",
        color: C.darkText
      });
      s.addText("→ " + item.how, {
        x: 5.7, y: 1.95 + i * 0.75, w: 3.5, h: 0.3, fontSize: 11, fontFace: "Microsoft YaHei",
        color: C.muted
      });
    });

    // Bottom quote
    s.addShape("rect", { x: 0.5, y: 5.1, w: 9, h: 0.4, fill: { color: C.teal } });
    s.addText("WorkBuddy 不吹牛：能做的马上做，做不到的坦诚说。", {
      x: 0.7, y: 5.1, w: 8.6, h: 0.4, fontSize: 14, fontFace: "Microsoft YaHei",
      color: C.white, valign: "middle", align: "center", margin: [0, 0, 0, 12]
    });
  }

  // ===== SLIDE 15: 落地路径 =====
  {
    const s = pres.addSlide();
    s.background = { color: C.lightBg };
    s.addShape("rect", { x: 0, y: 0, w: 10, h: 0.8, fill: { color: C.dark } });
    s.addShape("rect", { x: 0, y: 0.75, w: 10, h: 0.05, fill: { color: C.teal } });
    s.addText("落地路径：4步走", {
      x: 0.5, y: 0.1, w: 8, h: 0.6, fontSize: 28, fontFace: "Microsoft YaHei",
      color: C.white, bold: true
    });

    const steps = [
      { num: "1", title: "先跑起来", desc: "一个AI智能体\n已有基础设施", color: C.teal },
      { num: "2", title: "配置常用技能", desc: "数据查询、报表\n待办、消息等", color: C.blue },
      { num: "3", title: "设置自动化", desc: "日报、早报\n数据同步等定时任务", color: C.purple },
      { num: "4", title: "持续扩展", desc: "根据业务需求\n随时增加新能力", color: C.gold },
    ];

    steps.forEach((step, i) => {
      const x = 0.5 + i * 2.35;
      // Big number
      s.addShape("oval", { x: x + 0.6, y: 1.3, w: 1.2, h: 1.2, fill: { color: step.color } });
      s.addText(step.num, {
        x: x + 0.6, y: 1.3, w: 1.2, h: 1.2, fontSize: 36, fontFace: "Arial",
        color: C.white, bold: true, align: "center", valign: "middle"
      });
      // Title
      s.addText(step.title, {
        x: x + 0.1, y: 2.7, w: 2.1, h: 0.4, fontSize: 18, fontFace: "Microsoft YaHei",
        color: C.darkText, bold: true, align: "center"
      });
      // Description
      s.addText(step.desc, {
        x: x + 0.1, y: 3.15, w: 2.1, h: 0.6, fontSize: 12, fontFace: "Microsoft YaHei",
        color: C.muted, align: "center"
      });
      // Arrow
      if (i < 3) {
        s.addText("→", {
          x: x + 2.2, y: 1.7, w: 0.3, h: 0.5, fontSize: 24, fontFace: "Arial",
          color: step.color, align: "center", valign: "middle"
        });
      }
    });

    // Tips
    s.addText("给同行的建议", {
      x: 0.5, y: 4.2, w: 4, h: 0.4, fontSize: 18, fontFace: "Microsoft YaHei", color: C.teal, bold: true
    });
    const tips = [
      "不要等AI「完美」了再用，边用边进化",
      "从最高频的痛点开始（数据查询、日报汇总）",
      "让AI成为团队标配，而不是少数人的玩具",
    ];
    tips.forEach((tip, i) => {
      s.addShape("oval", { x: 0.65, y: 4.65 + i * 0.35, w: 0.15, h: 0.15, fill: { color: C.teal } });
      s.addText(tip, {
        x: 0.9, y: 4.6 + i * 0.35, w: 8, h: 0.35, fontSize: 13, fontFace: "Microsoft YaHei",
        color: C.darkText
      });
    });
  }

  // ===== SLIDE 16: 结尾 =====
  {
    const s = pres.addSlide();
    s.background = { color: C.dark };
    s.addShape("rect", { x: 0, y: 0, w: 10, h: 0.06, fill: { color: C.teal } });
    // Central icon
    s.addShape("oval", { x: 4.3, y: 0.8, w: 1.4, h: 1.4, fill: { color: C.teal }, transparency: 20 });
    s.addImage({ data: icons.rocket, x: 4.55, y: 1.05, w: 0.9, h: 0.9 });
    // Main text
    s.addText("会发微信就会用 WorkBuddy", {
      x: 1, y: 2.6, w: 8, h: 0.7, fontSize: 32, fontFace: "Microsoft YaHei",
      color: C.white, bold: true, align: "center"
    });
    s.addShape("rect", { x: 4, y: 3.5, w: 2, h: 0.03, fill: { color: C.teal } });
    s.addText("当一个AI住进门店", {
      x: 1, y: 3.7, w: 8, h: 0.5, fontSize: 20, fontFace: "Microsoft YaHei",
      color: C.tealMint, align: "center"
    });
    s.addText("效率革命，从现在开始", {
      x: 1, y: 4.2, w: 8, h: 0.5, fontSize: 18, fontFace: "Microsoft YaHei",
      color: C.muted, align: "center"
    });
    s.addShape("rect", { x: 0, y: 5.565, w: 10, h: 0.06, fill: { color: C.teal } });
  }

  // Save
  const outputPath = "/root/.openclaw/workspace/presentation/WorkBuddy_房产中介门店提效实战.pptx";
  await pres.writeFile({ fileName: outputPath });
  console.log("✅ PPTX saved to:", outputPath);
}

createPresentation().catch(err => {
  console.error("❌ Error:", err);
  process.exit(1);
});
