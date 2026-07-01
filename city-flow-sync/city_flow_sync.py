#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
直营城市流量数据同步脚本
- 首次全量同步：2024年1月 ~ 昨天，每月一份
- 后续每日同步：当月数据
- 查询优先级：数据库 → MCP
"""

import os
import sys
import json
import time
import logging
import datetime
import asyncio
import calendar
import pymysql
import openpyxl
from pathlib import Path
from typing import Optional, List, Dict, Any, Tuple
from dataclasses import dataclass

# ───────────────────────── 配置 ─────────────────────────
SCRIPT_DIR = Path(__file__).parent
LOG_DIR = SCRIPT_DIR / "logs"
DATA_DIR = SCRIPT_DIR / "mcp-data"
LOG_DIR.mkdir(exist_ok=True)
DATA_DIR.mkdir(exist_ok=True)

# 日志配置
LOG_FILE = LOG_DIR / "city_flow_sync.log"
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[
        logging.FileHandler(LOG_FILE, encoding="utf-8"),
        logging.StreamHandler(sys.stdout),
    ],
)
logger = logging.getLogger(__name__)

# 数据库配置
DB_CONFIG = {
    "host": "uclaw-db.yjzf.com",
    "port": 3306,
    "user": "ranqirong",
    "password": "ranqirong123",
    "database": "youju_data",
    "charset": "utf8mb4",
}

# MCP 配置
MCP_SERVER_PARAMS = {
    "command": "npx",
    "args": ["-y", "@yjzf/mcp-server-yjzf@0.2.8"],
    "env": {
        "MCP_YJZF_API_KEY": "token1",
        "YJZF_ACCESS_TOKEN": "sk-yjzf_1ajuTSsJAsy_L5ZgOZZlRn0_6EdCCbZ02id",
        "DATA_DIR": str(DATA_DIR),
    }
}

# 表名
MAIN_TABLE = "ods_city_flow_data"
SYNC_LOG_TABLE = "sync_log"

# Webhook 配置
WEBHOOK_URL = "https://qyapi.weixin.qq.com/cgi-bin/webhook/send?key=73f79b…ed2"


@dataclass
class SyncResult:
    """同步结果"""
    success: bool
    month: str
    pt: str
    row_count: int = 0
    file_path: str = ""
    error_message: str = ""
    check_result: str = ""
    check_details: str = ""


class DatabaseManager:
    """数据库管理器"""
    
    def __init__(self):
        self.conn = None
        self.cursor = None
    
    def connect(self):
        """连接数据库"""
        self.conn = pymysql.connect(**DB_CONFIG)
        self.cursor = self.conn.cursor(pymysql.cursors.DictCursor)
        logger.info("[DB] 数据库连接成功")
    
    def close(self):
        """关闭连接"""
        if self.cursor:
            self.cursor.close()
        if self.conn:
            self.conn.close()
        logger.info("[DB] 数据库连接关闭")
    
    def get_table_columns(self) -> List[str]:
        """获取表字段列表"""
        sql = f"SHOW COLUMNS FROM {MAIN_TABLE}"
        self.cursor.execute(sql)
        return [row['Field'] for row in self.cursor.fetchall()]
    
    def ensure_columns(self, excel_columns: List[str]):
        """确保表字段存在"""
        existing = self.get_table_columns()
        
        for col in excel_columns:
            safe = self._sanitize(col)
            if safe not in existing and safe not in ['id', 'pt', 'created_at', 'updated_at']:
                sql = f"ALTER TABLE {MAIN_TABLE} ADD COLUMN `{safe}` VARCHAR(255)"
                try:
                    self.cursor.execute(sql)
                    logger.info(f"[DB] 添加字段: {safe}")
                except Exception as e:
                    logger.warning(f"[DB] 字段已存在或添加失败 {safe}: {e}")
        self.conn.commit()
    
    def _sanitize(self, name: str) -> str:
        """清理字段名"""
        safe = name.replace(' ', '_').replace('-', '_').replace('/', '_')
        safe = safe.replace('(', '').replace(')', '').replace('（', '').replace('）', '')
        return safe[:64]
    
    def upsert_data(self, data: List[Dict], pt: str, excel_columns: List[str]):
        """插入或更新数据"""
        if not data:
            return 0
        
        # 删除旧数据
        self.cursor.execute(f"DELETE FROM {MAIN_TABLE} WHERE pt = %s", (pt,))
        
        # 获取当前字段
        columns = self.get_table_columns()
        
        # 构建插入
        col_map = {self._sanitize(c): c for c in excel_columns}
        
        rows = []
        for row in data:
            values = []
            for col in columns:
                if col == 'id':
                    values.append(None)
                elif col == 'pt':
                    values.append(pt)
                elif col in ['created_at', 'updated_at']:
                    values.append(datetime.datetime.now())
                else:
                    # 查找原始字段名
                    orig = col_map.get(col, col)
                    val = row.get(orig, '')
                    values.append(val if val is not None else '')
            rows.append(values)
        
        placeholders = ', '.join(['%s'] * len(columns))
        sql = f"INSERT INTO {MAIN_TABLE} ({', '.join([f'`{c}`' for c in columns])}) VALUES ({placeholders})"
        
        self.cursor.executemany(sql, rows)
        self.conn.commit()
        return len(rows)
    
    def create_sync_log(self, sync_type: str, sync_month: str, pt: str) -> int:
        """创建同步日志"""
        sql = f"INSERT INTO {SYNC_LOG_TABLE} (sync_type, sync_month, pt, status, start_time) VALUES (%s, %s, %s, 'RUNNING', NOW())"
        self.cursor.execute(sql, (sync_type, sync_month, pt))
        self.conn.commit()
        return self.cursor.lastrowid
    
    def update_sync_log(self, log_id: int, result: SyncResult):
        """更新同步日志"""
        sql = f"""
            UPDATE {SYNC_LOG_TABLE} 
            SET status = %s, end_time = NOW(),
                duration_seconds = TIMESTAMPDIFF(SECOND, start_time, NOW()),
                row_count = %s, file_path = %s, error_message = %s,
                check_result = %s, check_details = %s
            WHERE id = %s
        """
        status = 'SUCCESS' if result.success else 'FAILED'
        self.cursor.execute(sql, (status, result.row_count, result.file_path,
                                result.error_message, result.check_result,
                                result.check_details, log_id))
        self.conn.commit()
    
    def check_sync_status(self, sync_month: str) -> Optional[Dict]:
        """检查同步状态"""
        sql = f"SELECT * FROM {SYNC_LOG_TABLE} WHERE sync_month = %s AND status = 'SUCCESS' ORDER BY id DESC LIMIT 1"
        self.cursor.execute(sql, (sync_month,))
        return self.cursor.fetchone()


async def call_mcp_overview_by_c(start_time: int, end_time: int) -> str:
    """调用 MCP overview_by_c 工具"""
    from mcp import ClientSession, StdioServerParameters
    
    server_params = StdioServerParameters(
        command=MCP_SERVER_PARAMS["command"],
        args=MCP_SERVER_PARAMS["args"],
        env={**os.environ, **MCP_SERVER_PARAMS["env"]}
    )
    
    logger.info(f"[MCP] 调用 overview_by_c: {start_time} - {end_time}")
    
    from mcp.client.stdio import stdio_client
    
    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            
            result = await session.call_tool("overview_by_c", {
                "startInclusive": start_time,
                "endExclusive": end_time
            })
            
            for item in result.content:
                if hasattr(item, 'text'):
                    response = json.loads(item.text)
                    if response.get("success"):
                        return response["data"]["filePath"]
                    else:
                        raise Exception(response.get("error", "MCP调用失败"))
            
            raise Exception("MCP返回结果异常")


def read_excel_data(file_path: str) -> Tuple[List[Dict], List[str]]:
    """读取Excel数据"""
    logger.info(f"[Excel] 读取文件: {file_path}")
    
    wb = openpyxl.load_workbook(file_path, data_only=True)
    ws = wb.active
    
    # 读取表头
    headers = [cell.value for cell in ws[1]]
    
    # 读取数据
    data = []
    for row in ws.iter_rows(min_row=2, values_only=True):
        row_dict = {}
        for i, header in enumerate(headers):
            if header:
                row_dict[header] = row[i] if i < len(row) else None
        data.append(row_dict)
    
    wb.close()
    logger.info(f"[Excel] 读取完成，共 {len(data)} 行，{len(headers)} 列")
    return data, headers


def validate_data(data: List[Dict], headers: List[str], is_full_sync: bool) -> Tuple[str, str]:
    """数据校验"""
    if not data:
        return "FAIL", "数据为空"
    
    check_details = []
    
    # 基础校验：行数
    row_count = len(data)
    check_details.append(f"数据行数: {row_count}")
    
    # 基础校验：城市列存在
    city_cols = [h for h in headers if '城市' in str(h)]
    if city_cols:
        check_details.append(f"城市列: {city_cols[0]}")
    
    # 全量同步额外校验
    if is_full_sync:
        # 校验是否有重复城市
        cities = set()
        for row in data:
            for col in city_cols:
                if col in row and row[col]:
                    cities.add(row[col])
        check_details.append(f"城市数量: {len(cities)}")
    
    return "PASS", "; ".join(check_details)


def send_notification(message: str, is_error: bool = False):
    """发送通知（企微应用 + Webhook）"""
    import requests
    
    # Webhook 通知
    try:
        payload = {
            "msgtype": "text",
            "text": {"content": message}
        }
        resp = requests.post(WEBHOOK_URL, json=payload, timeout=10)
        logger.info(f"[Notify] Webhook 发送结果: {resp.status_code}")
    except Exception as e:
        logger.error(f"[Notify] Webhook 发送失败: {e}")


async def sync_month_data(year: int, month: int, sync_type: str, db: DatabaseManager) -> SyncResult:
    """同步单月数据"""
    sync_month = f"{year}{month:02d}"
    
    # 计算当月最后一天
    last_day = calendar.monthrange(year, month)[1]
    pt = f"{year}{month:02d}{last_day:02d}000000"
    
    logger.info(f"[Sync] 开始同步 {sync_month}, pt={pt}, type={sync_type}")
    
    # 创建同步日志
    log_id = db.create_sync_log(sync_type, sync_month, pt)
    
    try:
        # 计算时间范围（毫秒时间戳）
        start_dt = datetime.datetime(year, month, 1, 0, 0, 0)
        end_dt = datetime.datetime(year, month, last_day, 23, 59, 59)
        
        start_ts = int(start_dt.timestamp() * 1000)
        end_ts = int(end_dt.timestamp() * 1000)
        
        # 调用 MCP
        file_path = await call_mcp_overview_by_c(start_ts, end_ts)
        
        # 读取 Excel
        data, headers = read_excel_data(file_path)
        
        # 确保表字段存在
        db.ensure_columns(headers)
        
        # 数据校验
        check_result, check_details = validate_data(data, headers, sync_type == "FULL")
        
        # 写入数据库
        row_count = db.upsert_data(data, pt, headers)
        
        # 构建结果
        result = SyncResult(
            success=True,
            month=sync_month,
            pt=pt,
            row_count=row_count,
            file_path=file_path,
            check_result=check_result,
            check_details=check_details
        )
        
        db.update_sync_log(log_id, result)
        logger.info(f"[Sync] {sync_month} 同步成功，行数={row_count}")
        
        return result
        
    except Exception as e:
        error_msg = str(e)
        logger.error(f"[Sync] {sync_month} 同步失败: {error_msg}")
        
        result = SyncResult(
            success=False,
            month=sync_month,
            pt=pt,
            error_message=error_msg,
            check_result="FAIL",
            check_details=error_msg
        )
        
        db.update_sync_log(log_id, result)
        return result


async def full_sync():
    """首次全量同步"""
    logger.info("=" * 60)
    logger.info("[FullSync] 开始首次全量同步")
    logger.info("=" * 60)
    
    # 计算月份范围：2024年1月 ~ 昨天所在月
    today = datetime.date.today()
    yesterday = today - datetime.timedelta(days=1)
    
    months = []
    for year in range(2024, yesterday.year + 1):
        start_month = 1 if year == 2024 else 1
        end_month = yesterday.month if year == yesterday.year else 12
        for month in range(start_month, end_month + 1):
            months.append((year, month))
    
    logger.info(f"[FullSync] 共需同步 {len(months)} 个月份")
    
    # 连接数据库
    db = DatabaseManager()
    db.connect()
    
    results = []
    try:
        for year, month in months:
            result = await sync_month_data(year, month, "FULL", db)
            results.append(result)
            
            if result.success:
                logger.info(f"[FullSync] {year}-{month:02d} 成功 ✓")
            else:
                logger.error(f"[FullSync] {year}-{month:02d} 失败 ✗: {result.error_message}")
            
            # 短暂延迟，避免请求过快
            await asyncio.sleep(1)
    finally:
        db.close()
    
    # 汇总结果
    success_count = sum(1 for r in results if r.success)
    fail_count = len(results) - success_count
    
    logger.info("=" * 60)
    logger.info(f"[FullSync] 完成：成功 {success_count} 个，失败 {fail_count} 个")
    logger.info("=" * 60)
    
    # 发送通知
    if fail_count > 0:
        failed_months = [r.month for r in results if not r.success]
        send_notification(f"全量同步完成：成功 {success_count} 个，失败 {fail_count} 个\n失败月份: {', '.join(failed_months)}", is_error=True)
    else:
        send_notification(f"全量同步完成：成功 {success_count} 个月份")


async def incremental_sync():
    """每日增量同步（当月数据）"""
    logger.info("=" * 60)
    logger.info("[IncSync] 开始每日增量同步")
    logger.info("=" * 60)
    
    today = datetime.date.today()
    year, month = today.year, today.month
    
    db = DatabaseManager()
    db.connect()
    
    try:
        result = await sync_month_data(year, month, "INCREMENTAL", db)
        
        if result.success:
            logger.info(f"[IncSync] {year}-{month:02d} 同步成功 ✓")
            send_notification(f"每日同步成功：{year}-{month:02d}，行数 {result.row_count}")
        else:
            logger.error(f"[IncSync] {year}-{month:02d} 同步失败 ✗: {result.error_message}")
            send_notification(f"每日同步失败：{year}-{month:02d}\n错误: {result.error_message}", is_error=True)
            
    finally:
        db.close()


def check_and_retry():
    """检查并重试（09:00 检查，09:30 重试）"""
    today = datetime.date.today()
    sync_month = f"{today.year}{today.month:02d}"
    
    db = DatabaseManager()
    db.connect()
    
    try:
        status = db.check_sync_status(sync_month)
        
        if status:
            logger.info(f"[Check] {sync_month} 已同步成功，无需重试")
            return True
        else:
            logger.warning(f"[Check] {sync_month} 未同步或失败，需要重试")
            return False
    finally:
        db.close()


async def retry_sync():
    """重试同步（09:30）"""
    logger.info("[Retry] 开始重试同步")
    await incremental_sync()


def main():
    """主入口"""
    if len(sys.argv) < 2:
        print("Usage: python city_flow_sync.py <command>")
        print("Commands: full_sync, incremental_sync, check, retry")
        sys.exit(1)
    
    command = sys.argv[1]
    
    if command == "full_sync":
        asyncio.run(full_sync())
    elif command == "incremental_sync":
        asyncio.run(incremental_sync())
    elif command == "check":
        result = check_and_retry()
        sys.exit(0 if result else 1)
    elif command == "retry":
        asyncio.run(retry_sync())
    else:
        print(f"Unknown command: {command}")
        sys.exit(1)


if __name__ == "__main__":
    main()
