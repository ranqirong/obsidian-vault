# 自动化任务配置

> 更新时间：2026-05-19
> 云端环境：OpenClaw WorkBuddy
> 公网IP：39.108.169.32

---

## 环境信息

### 系统依赖（已就绪）
- **Python**: 3.11.2
- **Node.js + npx**: 11.9.0
- **操作系统**: Linux

### Python包（已安装）
```bash
pip3 install openpyxl pymysql python-docx pypdf python-pptx requests
```

### 企微IP白名单配置（必须）

**请将以下IP添加到「优居数据」应用的可信IP列表：**
```
39.108.169.32
```

**配置路径**：企微管理后台 → 应用管理 → 优居数据 → 企业可信IP

---

## 三个自动化任务

### 任务1：业务策略中心每日文件学习
- **执行时间**: 每天 09:00
- **Cron表达式**: `0 9 * * *`
- **执行脚本**: `./run_task1_file_learning.sh`
- **功能**: 执行微盘业务策略中心文件的增量学习任务

**⚠️ 前置条件**:
- 需要上传 `batch_learn_files_v2.py` 脚本
- 需要适配微盘API访问（原脚本依赖本地同步目录）

### 任务2：优房业务线每日早安推送
- **执行时间**: 每天 07:00
- **Cron表达式**: `0 7 * * *`
- **执行脚本**: `./run_task2_morning_greeting.sh`
- **功能**: 向优房业务线群发送每日早安图片和正能量激励语

**⚠️ 前置条件**:
- 需要上传 `send_daily_image.py` 脚本
- 需要上传 `优房业务线上线下体系图.png` 图片
- Webhook URL: `https://qyapi.weixin.qq.com/cgi-bin/webhook/send?key=3eecbb04-71ae-4438-b18d-bb7255620b43`

### 任务3：招商合同每日同步
- **执行时间**: 每天 08:00
- **Cron表达式**: `0 8 * * *`
- **执行脚本**: `./run_task3_contract_sync.sh`
- **功能**: 招商加盟合同每日增量同步

**⚠️ 前置条件**:
- 需要上传 `franchising_daily_sync.py` 脚本
- 需要数据库防火墙放行云端IP（`39.108.169.32`）
- 数据库连接：`uclaw-db.yjzf.com:3306/youju_data`
- MCP版本：`@yjzf/mcp-server-yjzf@0.2.8`

---

## 快速开始

### 1. 上传脚本文件

请将以下文件上传到云端工作目录：

```
/root/.openclaw/workspace/
├── Claw/脚本工具/
│   ├── send_daily_image.py              # 任务2脚本
│   ├── batch_learn_files_v2.py         # 任务1脚本
│   └── 优房业务线上线下体系图.png        # 任务2图片
└── 2026-05-14-task-13/
    ├── franchising_daily_sync.py        # 任务3脚本
    └── logs/                            # 任务3日志目录
```

### 2. 配置企微IP白名单

在企微管理后台添加IP：`39.108.169.32`

### 3. 配置数据库防火墙（任务3）

联系运维将 `39.108.169.32` 加入 `uclaw-db.yjzf.com` 的白名单

### 4. 手动测试任务

```bash
# 测试任务1
cd /root/.openclaw/workspace/automation-tasks
./run_task1_file_learning.sh

# 测试任务2
./run_task2_morning_greeting.sh

# 测试任务3
./run_task3_contract_sync.sh
```

### 5. 配置定时任务（推荐方式）

由于当前环境需要设备配对授权才能使用 `openclaw cron`，建议采用以下替代方案：

#### 方案A：使用系统crontab（推荐）

```bash
# 编辑crontab
crontab -e

# 添加以下行
0 7 * * * /root/.openclaw/workspace/automation-tasks/run_task2_morning_greeting.sh >> /root/.openclaw/workspace/automation-tasks/task2.log 2>&1
0 8 * * * /root/.openclaw/workspace/automation-tasks/run_task3_contract_sync.sh >> /root/.openclaw/workspace/automation-tasks/task3.log 2>&1
0 9 * * * /root/.openclaw/workspace/automation-tasks/run_task1_file_learning.sh >> /root/.openclaw/workspace/automation-tasks/task1.log 2>&1
```

#### 方案B：使用OpenClaw HEARTBEAT（待设备授权完成后）

设备授权完成后，可以在 HEARTBEAT.md 中配置定时检查

---

## 注意事项

1. **任务1需要特别适配**：原脚本依赖 WeCom 微盘本地同步目录，云端没有此路径，需改为 API 方式读取微盘文件
2. **任务3数据库防火墙**：确认云端IP在 `uclaw-db.yjzf.com` 的访问白名单中
3. **MCP版本监控**：`@yjzf/mcp-server-yjzf` 版本升级后需同步更新脚本中的版本号
4. **时区**：当前服务器时区为 `Asia/Shanghai`（UTC+8），定时任务时间正确
5. **原机器自动化已停止**，请勿在两个环境同时运行，避免重复推送

---

## 故障排查

### 任务执行失败

1. 检查脚本文件是否存在
2. 检查日志文件：`task1.log`, `task2.log`, `task3.log`
3. 手动执行脚本查看错误信息

### 企微推送失败（errcode 60020）

- 检查IP白名单是否配置正确
- 执行 `curl ifconfig.me` 确认当前公网IP

### 数据库连接失败

- 检查数据库防火墙白名单
- 确认数据库服务正常运行
- 检查数据库账号密码是否正确

---

## 联系支持

如有问题，请联系运维团队或查看 OpenClaw 文档。
