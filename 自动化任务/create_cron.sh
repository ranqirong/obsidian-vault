#!/bin/bash
# 创建GERD日报定时任务

openclaw cron add \
  --name "gerd-daily-report" \
  --cron "10 22 * * *" \
  --tz "Asia/Shanghai" \
  --description "GERD智能日报自动推送" \
  --message "cd /root/.openclaw/workspace/自动化任务 && python3 gerd_daily_report.py"
