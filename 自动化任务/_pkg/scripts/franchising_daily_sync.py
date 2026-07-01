#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ods_franchising_agreement_da 招商加盟合同每日同步脚本
南京服务器/Mac通用版本 (2026-05-14 / 更新 2026-06-30)
通过 Python MCP 客户端调用 investment_contract 工具，生成 Excel 后写入腾讯云数据库。
v1.1: 新增全量对齐 + 变更日志追踪，每次同步确保与 ERP 数据完全一致。
v1.2: MCP 版本升级 0.2.8；DB_CONFIG.host 改为 134.175.128.94（Mac直连腾讯云）
v1.3: 数据库切换至 uclaw-db.yjzf.com；新增主表自动建表（CREATE TABLE IF NOT EXISTS）
v1.4: 新增数据安全防护机制 — 当 MCP 异常导致大批量删除时自动中止并报警
"""

import os
import sys
import json
import time
import logging
import datetime
import re
import asyncio
import openpyxl
import pymysql
from collections import defaultdict

# ───────────────────────── 日志配置 ─────────────────────────
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
LOG_DIR = os.path.join(SCRIPT_DIR, "logs")
DATA_DIR = os.path.join(SCRIPT_DIR, "mcp-data", "yjzf-data")
os.makedirs(LOG_DIR, exist_ok=True)
os.makedirs(DATA_DIR, exist_ok=True)

LOG_FILE = os.path.join(LOG_DIR, "franchising_sync.log")

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[
        logging.FileHandler(LOG_FILE, encoding="utf-8"),
        logging.StreamHandler(sys.stdout),
    ],
)
logger = logging.getLogger(__name__)

# ───────────────────────── 配置 ─────────────────────────
# MCP 服务器参数（通过 npx 启动子进程）
MCP_SERVER_PARAMS = {
    "command": "npx",
    "args": ["-y", "@yjzf/mcp-server-yjzf@0.5.2"],
    "env": {
        "MCP_YJZF_API_KEY": "token1",
        "YJZF_ACCESS_TOKEN": "sk-yjzf_1ajuTSsJAsy_L5ZgOZZlRn0_6EdCCbZ02id",
        "DATA_DIR": DATA_DIR,
    }
}

# 数据库连接配置（uclaw-db.yjzf.com）
DB_CONFIG = {
    "host": "uclaw-db.yjzf.com",
    "port": 3306,
    "user": "ranqirong",
    "password": "ranqirong123",
    "database": "youju_data",
    "charset": "utf8mb4",
}

TABLE_NAME = "ods_franchising_agreement_da"
CHANGELOG_TABLE = "ods_franchising_agreement_da_changelog"

# ───────────────────── 安全防护阈值 ─────────────────────────
# 当待删除记录数超过以下任一阈值时，中止同步并报警
SAFETY_THRESHOLD_DELETE_COUNT = 500       # 绝对数量阈值
SAFETY_THRESHOLD_DELETE_RATIO = 0.10      # 相对比例阈值（10%）
SAFETY_MIN_EXCEL_CITIES = 15              # 最少成功导出的城市数量
SAFETY_MIN_EXCEL_ROWS = 5000              # 最少 Excel 总行数

# 企业微信报警 Webhook（测试地址）
WEBHOOK_ALERT_URL = "https://qyapi.weixin.qq.com/cgi-bin/webhook/send?key=48b3c302-5bb0-4d40-8a47-4f0b66f59c0d"

# ───────────────────── 区域划分规则 ─────────────────────────
# 客户服务跟进表路径
CUSTOMER_SERVICE_FILE = "/root/.openclaw/media/inbound/客户服务跟进---1245fbe4-a606-4287-b11a-19d60326b1ec.xlsx"

# 缓存区域映射
_region_mapping = None

def load_region_mapping() -> dict:
    """从客户服务跟进表加载城市+姓名->组别映射"""
    global _region_mapping
    if _region_mapping is not None:
        return _region_mapping
    
    _region_mapping = {}
    try:
        if os.path.exists(CUSTOMER_SERVICE_FILE):
            wb = openpyxl.load_workbook(CUSTOMER_SERVICE_FILE)
            ws = wb.active
            for row in ws.iter_rows(min_row=2, values_only=True):
                if len(row) >= 3:
                    city, group, member = row[0], row[1], row[2]
                    if member and city:
                        # 提取姓名（括号前的部分）
                        name = member.split('(')[0].strip() if '(' in str(member) else str(member).strip()
                        # 使用 城市+姓名 作为key，防止不同城市人名重复
                        key = f"{city}-{name}"
                        # 区域格式：只保留组别
                        _region_mapping[key] = group
            logger.info(f"从客户服务跟进表加载了 {len(_region_mapping)} 个城市+姓名区域映射")
        else:
            logger.warning(f"客户服务跟进表不存在: {CUSTOMER_SERVICE_FILE}")
    except Exception as e:
        logger.error(f"加载客户服务跟进表失败: {e}")
    
    return _region_mapping


def get_region(city: str, adder_name: str) -> str:
    """根据城市和添加人姓名获取区域（组别）
    
    规则：
    1. 重庆优先：按MLS目标分解表小组划分（2026-06-26更新），覆盖客户服务跟进表
    2. 其他城市：从客户服务跟进表查找，必须城市+姓名都匹配才使用
    3. 找不到映射但城市是广州的，按原有规则（广州番禺/广州海白/广州其他）
    4. 其他情况返回城市名
    """
    # 重庆优先使用MLS小组划分（2026-06-26更新），覆盖客户服务跟进表的旧映射
    # 来源：MLS目标分解和小组划分表
    # 不在下表中的重庆人员继续走后续逻辑
    if "重庆" in city:
        chongqing_teams = {
            # 攻坚队
            "王明娟": "攻坚队", "陈龙": "攻坚队", "谌清清": "攻坚队", "林滔": "攻坚队",
            # 勇猛队
            "周家林": "勇猛队", "吴骏杰": "勇猛队", "李垚": "勇猛队", "龚红艳": "勇猛队",
            "秦剑虹": "勇猛队", "陈娟": "勇猛队", "张伶裕": "勇猛队", "司耀华": "勇猛队",
            # DDK
            "文林": "DDK", "李沙": "DDK", "文庆": "DDK", "邓勇": "DDK",
            "范思露": "DDK", "卢玲玲": "DDK", "谭连连": "DDK", "王建莲": "DDK",
            # 中台组
            "刘红炉": "中台组", "曹萍萍": "中台组", "杨梅": "中台组", "袁丽": "中台组",
            "杨欣": "中台组", "王敏": "中台组", "张娅": "中台组",
            # 阿坤组
            "杨友坤": "阿坤组", "陈霞": "阿坤组", "李萍": "阿坤组", "向洁": "阿坤组",
            "蒋文静": "阿坤组", "李婷婷": "阿坤组", "冉欢欢": "阿坤组", "包小娅": "阿坤组",
            # 金满仓
            "徐姝媛": "金满仓", "罗琼": "金满仓", "刘艳红": "金满仓", "唐国琴": "金满仓",
            "付维": "金满仓", "周滢": "金满仓", "张洁": "金满仓", "牟佳": "金满仓", "冉启佳": "金满仓",
            # 乘风队
            "邹映琳": "乘风队", "杨兵": "乘风队", "李晓庆": "乘风队", "阎娟": "乘风队",
            "张亚平": "乘风队", "夏明静": "乘风队", "杜苏平": "乘风队", "邢冬梅": "乘风队",
        }
        if adder_name in chongqing_teams:
            return chongqing_teams[adder_name]
        # 不在MLS小组表中的重庆人员，返回城市名
        return city
    
    # 其他城市从客户服务跟进表获取（使用城市+姓名作为key）
    mapping = load_region_mapping()
    key = f"{city}-{adder_name}"
    if key in mapping:
        return mapping[key]
    
    # 回退到原有逻辑（仅广州）
    if "广州" in city:
        guangzhou_panyu = {"肖勇", "李志毅", "黄泳钊", "彭世柱", "莫文亮"}
        guangzhou_haibai = {"何荣深", "代永远", "黄文广"}
        if adder_name in guangzhou_panyu:
            return "广州番禺"
        elif adder_name in guangzhou_haibai:
            return "广州海白"
        return "广州其他"
    
    # 找不到映射时返回城市
    return city


def is_mls(name: str) -> int:
    return 1 if name and "mls" in name.lower() else 0


def is_valid(status: str) -> int:
    return 1 if status in ("审核通过", "已签署") else 0


def parse_adder(raw: str) -> tuple[str, str]:
    if not raw:
        return "", ""
    parts = str(raw).strip().split("/")
    return parts[0].strip(), parts[1].strip() if len(parts) > 1 else ""


# ─────────────────────── MCP 调用 ─────────────────────────
async def call_mcp_tool() -> tuple[list[str], list[str]]:
    """通过 MCP Python 客户端调用 investment_contract 工具
    
    Returns:
        (excel_paths, failed_cities): 成功导出的文件路径列表 + 失败的城市名称列表
    """
    try:
        from mcp import ClientSession, StdioServerParameters
        from mcp.client.stdio import stdio_client
    except ImportError:
        logger.error("缺少 mcp 库，请执行: pip install mcp")
        raise

    logger.info("启动 MCP 服务...")
    server_params = StdioServerParameters(**MCP_SERVER_PARAMS)

    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            
            # 第一步：调用 brand_select 获取品牌ID
            logger.info("调用 brand_select 获取品牌ID...")
            brand_result = await session.call_tool("brand_select", {})
            
            brand_id = None
            for item in brand_result.content:
                if hasattr(item, "text"):
                    text = item.text
                    logger.info(f"brand_select 返回: {text[:500]}")
                    try:
                        data = json.loads(text)
                        if isinstance(data, dict):
                            # 单对象格式: {"brandId": "...", "autoSelected": true, ...}
                            brand_id = data.get("brandId")
                        elif isinstance(data, list) and len(data) > 0:
                            brand_id = data[0].get("brandId")
                        if brand_id:
                            logger.info(f"获取到品牌ID: {brand_id}")
                    except json.JSONDecodeError:
                        pass
            
            if not brand_id:
                raise RuntimeError("无法获取品牌ID")
            
            # 第二步：调用 branch_select 获取城市列表
            logger.info(f"调用 branch_select 获取城市列表 (brandId={brand_id})...")
            branch_result = await session.call_tool("branch_select", {"brandId": brand_id})
            
            branches = []
            for item in branch_result.content:
                if hasattr(item, "text"):
                    text = item.text
                    logger.info(f"branch_select 返回: {text[:200]}")
                    try:
                        data = json.loads(text)
                        if isinstance(data, list):
                            branches = data
                            logger.info(f"获取到 {len(branches)} 个城市")
                    except json.JSONDecodeError:
                        pass
            
            if not branches:
                raise RuntimeError("无法获取城市列表")
            
            # 第二步：遍历所有城市导出合同
            excel_paths = []
            failed_cities = []
            for branch in branches:
                branch_id = branch.get("branchId")
                city_code = branch.get("cityCode")
                branch_name = branch.get("branchName")
                
                if not branch_id or not city_code or not branch_name:
                    continue
                
                logger.info(f"导出城市: {branch_name} (ID: {branch_id}, Code: {city_code})")
                result = await session.call_tool("investment_contract", {
                    "branchId": branch_id,
                    "cityCode": city_code,
                    "branchName": branch_name,
                    "brandId": brand_id
                })

                # 解析返回内容，提取文件路径
                for item in result.content:
                    if hasattr(item, "text"):
                        text = item.text
                        logger.info(f"MCP 返回: {text[:200]}")
                        # 从返回文本中提取文件路径: 文件路径: /xxx/xxx.xlsx
                        match = re.search(r"文件路径[:：]\s*(/\S+\.xlsx)", text)
                        if match:
                            excel_path = match.group(1)
                            # 检查文件是否有效（非空且是有效的Excel文件）
                            if os.path.exists(excel_path) and os.path.getsize(excel_path) > 50:
                                logger.info(f"Excel 文件: {excel_path}")
                                excel_paths.append(excel_path)
                            else:
                                logger.warning(f"城市 {branch_name} 无合同数据或文件无效")
                                failed_cities.append(branch_name)
            
            if not excel_paths:
                raise RuntimeError("没有成功导出任何合同数据")
            
            logger.info(f"共导出 {len(excel_paths)} 个城市的合同数据，{len(failed_cities)} 个城市无数据")
            if failed_cities:
                logger.warning(f"无数据的城市列表: {', '.join(failed_cities[:20])}{'...' if len(failed_cities) > 20 else ''}")
            return excel_paths, failed_cities


# ─────────────────────── 数据处理 ─────────────────────────
def is_xlsx_file(file_path: str) -> bool:
    """通过文件头判断是否为真正的 .xlsx 文件 (zip 格式)"""
    try:
        with open(file_path, 'rb') as f:
            header = f.read(4)
            # .xlsx 文件以 PK\x03\x04 (zip 格式) 开头
            # .xls 文件以 \xd0\xcf\x11\xe0 (OLE 格式) 开头
            return header == b'PK\x03\x04' or header == b'PK\x05\x06' or header == b'PK\x07\x08'
    except:
        return False

def extract_city_from_filename(file_path: str) -> str:
    """从文件名中提取城市名称
    
    支持两种文件名格式：
    - 旧格式: 2026-05-29_092351_优居广州_招商加盟合同.xlsx
    - 新格式: 招商加盟合同明细_优居广州_2026-06-23_000043.xlsx
    """
    import re
    filename = os.path.basename(file_path)
    # 新格式优先: 招商加盟合同明细_优居广州_2026-06-23_000043.xlsx
    match = re.search(r'招商加盟合同[明细_]*(优居[^_\d]+|惠房[^_\d]+)_', filename)
    if match:
        return match.group(1)
    # 旧格式: 2026-05-29_092351_优居广州_招商加盟合同.xlsx
    match = re.search(r'_(优居[^_]+|惠房[^_]+)_招商加盟合同', filename)
    if match:
        return match.group(1)
    return ""


def read_excel_rows(excel_paths: list[str]) -> list[dict]:
    """读取多个 Excel 文件（支持 .xlsx 和 .xls 格式），合并返回标准化行数据列表"""
    all_rows = []
    all_headers = None
    
    for excel_path in excel_paths:
        try:
            # 从文件名提取城市名称
            city_name = extract_city_from_filename(excel_path)
            
            # 判断文件格式（根据文件内容而非扩展名）
            if is_xlsx_file(excel_path):
                # 使用 openpyxl 读取真正的 .xlsx 文件
                wb = openpyxl.load_workbook(excel_path)
                ws = wb.active
                headers = [c.value for c in ws[1]]
                
                if all_headers is None:
                    all_headers = headers
                    logger.info(f"Excel 列名: {headers}")
                
                file_rows = []
                for row in ws.iter_rows(min_row=2, values_only=True):
                    row_dict = dict(zip(headers, row))
                    row_dict['_city_from_filename'] = city_name  # 添加城市标记
                    file_rows.append(row_dict)
                
                logger.info(f"文件 {excel_path} (城市: {city_name}) 共 {len(file_rows)} 行数据")
                all_rows.extend(file_rows)
            else:
                # 使用 xlrd 读取 .xls 文件（或其他旧格式）
                import xlrd
                wb = xlrd.open_workbook(excel_path)
                ws = wb.sheet_by_index(0)
                
                # 第一行是表头
                headers = [ws.cell_value(0, col) for col in range(ws.ncols)]
                
                if all_headers is None:
                    all_headers = headers
                    logger.info(f"Excel 列名: {headers}")
                
                file_rows = []
                for row in range(1, ws.nrows):
                    row_data = [ws.cell_value(row, col) for col in range(ws.ncols)]
                    row_dict = dict(zip(headers, row_data))
                    row_dict['_city_from_filename'] = city_name  # 添加城市标记
                    file_rows.append(row_dict)
                
                logger.info(f"文件 {excel_path} (城市: {city_name}) 共 {len(file_rows)} 行数据")
                all_rows.extend(file_rows)
        except Exception as e:
            logger.warning(f"读取文件 {excel_path} 失败: {e}")
    
    logger.info(f"所有文件共 {len(all_rows)} 行数据")
    return all_rows


def build_rows(raw_list: list[dict], city_name: str = "") -> list[dict]:
    today = datetime.date.today()
    today_ym = today.strftime("%Y年%m月")
    result = []

    for item in raw_list:
        try:
            # MCP 导出字段名映射
            adder_raw = str(item.get("创建人", "") or "")
            adder_name, adder_phone = parse_adder(adder_raw)
            # 城市从文件名标记或参数传入，Excel 中没有城市字段
            city = item.get('_city_from_filename', '') or city_name or str(item.get("城市", "") or "")
            contract_name = str(item.get("合同名称", "") or "")
            status = str(item.get("合同状态", "") or "")

            add_time_raw = item.get("创建时间")
            add_date = None; add_month = ""; is_this_month = 0; add_time_str = None
            try:
                if add_time_raw:
                    if isinstance(add_time_raw, datetime.datetime):
                        dt = add_time_raw
                    elif isinstance(add_time_raw, str):
                        # 尝试解析日期时间格式
                        time_str = str(add_time_raw).strip()
                        if len(time_str) == 10:  # 只有日期，如 2022-08-31
                            dt = datetime.datetime.strptime(time_str, "%Y-%m-%d")
                        elif len(time_str) >= 19:  # 完整的日期时间
                            dt = datetime.datetime.strptime(time_str[:19], "%Y-%m-%d %H:%M:%S")
                        else:
                            dt = None
                    else:
                        dt = None
                    
                    if dt:
                        add_time_str = dt.strftime("%Y-%m-%d %H:%M:%S")
                        add_date = dt.date()
                        add_month = dt.strftime("%Y年%m月")
                        is_this_month = 1 if add_month == today_ym else 0
            except Exception as e:
                logger.debug(f"时间解析失败: {add_time_raw}, 错误: {e}")

            result.append({
                "城市": city,
                "区域": get_region(city, adder_name),
                "锁定状态": str(item.get("是否锁定", "") or ""),
                "合同名称": contract_name,
                "合同编号": str(item.get("合同编号", "") or ""),
                "合同状态": status,
                "甲方": str(item.get("甲方公司", "") or ""),
                "乙方": str(item.get("乙方公司", "") or ""),
                "签署方式": str(item.get("签署方式", "") or ""),
                "剩余打印次数": int(item.get("剩余打印次数") or 0),
                "关联订单编号": str(item.get("关联订单编号", "") or ""),
                "对应订单状态": str(item.get("对应订单类型", "") or ""),
                "添加人": adder_raw,
                "添加人姓名": adder_name,
                "添加人电话": adder_phone,
                "添加时间": add_time_str,
                "添加日期": add_date,
                "添加月份": add_month,
                "是否本月": is_this_month,
                "是否MLS合同": is_mls(contract_name),
                "是否有效": is_valid(status),
                "同步日期": today,
            })
        except Exception as e:
            logger.warning(f"数据行处理异常: {e}")

    return result


# ─────────────────────── 数据库操作 ─────────────────────────

def create_main_table(conn):
    """确保主表存在（幂等）"""
    sql = f"""
    CREATE TABLE IF NOT EXISTS `{TABLE_NAME}` (
        id BIGINT AUTO_INCREMENT PRIMARY KEY,
        城市 VARCHAR(100) DEFAULT '' COMMENT '城市',
        区域 VARCHAR(100) DEFAULT '' COMMENT '区域（广州细分番禺/海白/其他）',
        锁定状态 VARCHAR(20) DEFAULT '' COMMENT '锁定状态',
        合同名称 VARCHAR(500) DEFAULT '' COMMENT '合同名称',
        合同编号 VARCHAR(100) NOT NULL COMMENT '合同编号（业务主键）',
        合同状态 VARCHAR(50) DEFAULT '' COMMENT '合同状态',
        甲方 VARCHAR(500) DEFAULT '' COMMENT '甲方',
        乙方 VARCHAR(500) DEFAULT '' COMMENT '乙方',
        签署方式 VARCHAR(50) DEFAULT '' COMMENT '签署方式',
        剩余打印次数 INT DEFAULT 0 COMMENT '剩余打印次数',
        关联订单编号 VARCHAR(100) DEFAULT '' COMMENT '关联订单编号',
        对应订单状态 VARCHAR(50) DEFAULT '' COMMENT '对应订单状态',
        添加人 VARCHAR(100) DEFAULT '' COMMENT '添加人原始值（姓名/电话）',
        添加人姓名 VARCHAR(50) DEFAULT '' COMMENT '添加人姓名',
        添加人电话 VARCHAR(30) DEFAULT '' COMMENT '添加人电话',
        添加时间 DATETIME NULL COMMENT '合同添加时间',
        添加日期 DATE NULL COMMENT '添加日期',
        添加月份 VARCHAR(20) DEFAULT '' COMMENT '添加月份（YYYY年MM月）',
        是否本月 TINYINT DEFAULT 0 COMMENT '是否本月添加（1/0）',
        是否MLS合同 TINYINT DEFAULT 0 COMMENT '是否MLS合同（1/0）',
        是否有效 TINYINT DEFAULT 0 COMMENT '是否有效合同（审核通过/已签署=1）',
        同步日期 DATE NOT NULL COMMENT '最后同步日期',
        UNIQUE KEY uk_contract_no (合同编号),
        INDEX idx_city (城市),
        INDEX idx_region (区域),
        INDEX idx_status (合同状态),
        INDEX idx_add_month (添加月份),
        INDEX idx_is_valid (是否有效),
        INDEX idx_is_mls (是否MLS合同),
        INDEX idx_sync_date (同步日期)
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='招商加盟合同每日增量表'
    """
    with conn.cursor() as cur:
        cur.execute(sql)
    conn.commit()
    logger.info(f"主表 {TABLE_NAME} 确认存在")


def create_changelog_table(conn):
    """确保变更日志表存在（幂等）"""
    sql = f"""
    CREATE TABLE IF NOT EXISTS `{CHANGELOG_TABLE}` (
        id BIGINT AUTO_INCREMENT PRIMARY KEY,
        合同编号 VARCHAR(100) NOT NULL COMMENT '合同编号',
        变更类型 ENUM('新增','更新','删除') NOT NULL COMMENT '变更类型',
        城市 VARCHAR(100) DEFAULT '' COMMENT '城市',
        区域 VARCHAR(100) DEFAULT '' COMMENT '区域',
        合同名称 VARCHAR(500) DEFAULT '' COMMENT '合同名称',
        合同状态 VARCHAR(50) DEFAULT '' COMMENT '合同状态',
        甲方 VARCHAR(500) DEFAULT '' COMMENT '甲方',
        乙方 VARCHAR(500) DEFAULT '' COMMENT '乙方',
        签署方式 VARCHAR(50) DEFAULT '' COMMENT '签署方式',
        锁定状态 VARCHAR(20) DEFAULT '' COMMENT '锁定状态',
        关联订单编号 VARCHAR(100) DEFAULT '' COMMENT '关联订单编号',
        对应订单状态 VARCHAR(50) DEFAULT '' COMMENT '对应订单状态',
        添加人 VARCHAR(100) DEFAULT '' COMMENT '添加人',
        添加人姓名 VARCHAR(50) DEFAULT '' COMMENT '添加人姓名',
        添加时间 DATETIME NULL COMMENT '添加时间',
        变更字段 TEXT COMMENT 'JSON: 变更字段列表',
        旧值 TEXT COMMENT 'JSON: 旧值',
        新值 TEXT COMMENT 'JSON: 新值',
        变更时间 DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '记录时间',
        同步日期 DATE NOT NULL COMMENT '同步日期',
        INDEX idx_contract (合同编号),
        INDEX idx_sync_date (同步日期),
        INDEX idx_change_type (变更类型)
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='招商加盟合同变更日志'
    """
    with conn.cursor() as cur:
        cur.execute(sql)
    conn.commit()


def get_db_contracts(conn) -> dict:
    """获取数据库中所有合同编号及其关键字段，用于对比差异"""
    sql = f"""SELECT 合同编号, 城市, 区域, 合同名称, 合同状态, 甲方, 乙方,
        签署方式, 锁定状态, 关联订单编号, 对应订单状态, 添加人, 添加人姓名, 添加时间
        FROM `{TABLE_NAME}`"""
    with conn.cursor() as cur:
        cur.execute(sql)
        return {row[0]: {
            "城市": row[1] or "", "区域": row[2] or "", "合同名称": row[3] or "",
            "合同状态": row[4] or "", "甲方": row[5] or "", "乙方": row[6] or "",
            "签署方式": row[7] or "", "锁定状态": row[8] or "", "关联订单编号": row[9] or "",
            "对应订单状态": row[10] or "", "添加人": row[11] or "", "添加人姓名": row[12] or "",
            "添加时间": row[13],
        } for row in cur}


def log_changelog_deletions(conn, today, deleted_records: dict) -> int:
    """将需要删除的合同（ERP中已不存在）记录到变更日志"""
    if not deleted_records:
        return 0
    sql = f"""INSERT INTO `{CHANGELOG_TABLE}` (
        合同编号, 变更类型, 城市, 区域, 合同名称, 合同状态, 甲方, 乙方,
        签署方式, 锁定状态, 关联订单编号, 对应订单状态,
        添加人, 添加人姓名, 添加时间, 同步日期
    ) VALUES (%s, '删除', %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)"""

    rows = []
    for contract_no, info in deleted_records.items():
        add_time = info["添加时间"]
        if isinstance(add_time, datetime.datetime):
            add_time = add_time.strftime("%Y-%m-%d %H:%M:%S")
        rows.append((
            contract_no, info["城市"], info["区域"], info["合同名称"],
            info["合同状态"], info["甲方"], info["乙方"], info["签署方式"],
            info["锁定状态"], info["关联订单编号"], info["对应订单状态"],
            info["添加人"], info["添加人姓名"], add_time, today
        ))

    with conn.cursor() as cur:
        cur.executemany(sql, rows)
    conn.commit()
    logger.info(f"变更日志: 记录 {len(rows)} 条删除")
    return len(rows)


def delete_removed_contracts(conn, contract_nos: set) -> int:
    """从主表删除不在最新数据中的合同"""
    if not contract_nos:
        return 0
    sql = f"DELETE FROM `{TABLE_NAME}` WHERE 合同编号 = %s"
    with conn.cursor() as cur:
        cur.executemany(sql, [(c,) for c in contract_nos])
        affected = cur.rowcount
    conn.commit()
    return affected


COMPARE_FIELDS = [
    "城市", "区域", "合同名称", "合同状态", "甲方", "乙方",
    "签署方式", "锁定状态", "关联订单编号", "对应订单状态",
    "添加人", "添加人姓名",
]


def log_changelog_upserts(conn, today, rows: list[dict], existing: dict) -> tuple[int, int]:
    """对比差异，分别记录新增和更新到变更日志。返回 (新增数, 更新数)"""
    insert_sql = f"""INSERT INTO `{CHANGELOG_TABLE}` (
        合同编号, 变更类型, 城市, 区域, 合同名称, 合同状态, 甲方, 乙方,
        签署方式, 锁定状态, 关联订单编号, 对应订单状态,
        添加人, 添加人姓名, 添加时间, 变更字段, 旧值, 新值, 同步日期
    ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)"""

    inserts = []
    updates = []

    for row in rows:
        contract_no = row["合同编号"]
        if contract_no not in existing:
            inserts.append(row)
        else:
            old = existing[contract_no]
            changed_fields = []
            old_values = {}
            new_values = {}
            for f in COMPARE_FIELDS:
                old_val = str(old.get(f, "") or "").strip()
                new_val = str(row.get(f, "") or "").strip()
                if old_val != new_val:
                    changed_fields.append(f)
                    old_values[f] = old_val
                    new_values[f] = new_val
            if changed_fields:
                updates.append((row, changed_fields, old_values, new_values))

    changelog_rows = []

    for row in inserts:
        changelog_rows.append((
            row["合同编号"], "新增", row["城市"], row["区域"], row["合同名称"],
            row["合同状态"], row["甲方"], row["乙方"], row["签署方式"],
            row["锁定状态"], row["关联订单编号"], row["对应订单状态"],
            row["添加人"], row["添加人姓名"], row["添加时间"],
            None, None, None, today
        ))

    for row, fields, old_vals, new_vals in updates:
        changelog_rows.append((
            row["合同编号"], "更新", row["城市"], row["区域"], row["合同名称"],
            row["合同状态"], row["甲方"], row["乙方"], row["签署方式"],
            row["锁定状态"], row["关联订单编号"], row["对应订单状态"],
            row["添加人"], row["添加人姓名"], row["添加时间"],
            json.dumps(fields, ensure_ascii=False),
            json.dumps(old_vals, ensure_ascii=False),
            json.dumps(new_vals, ensure_ascii=False),
            today
        ))

    if changelog_rows:
        with conn.cursor() as cur:
            cur.executemany(insert_sql, changelog_rows)
        conn.commit()

    logger.info(f"变更日志: 新增 {len(inserts)} 条, 更新 {len(updates)} 条")
    return len(inserts), len(updates)


def send_alert(title: str, content: str):
    """发送企业微信报警消息"""
    try:
        import urllib.request
        payload = {
            "msgtype": "markdown",
            "markdown": {
                "content": f"## {title}\n{content}"
            }
        }
        data = json.dumps(payload).encode('utf-8')
        req = urllib.request.Request(
            WEBHOOK_ALERT_URL,
            data=data,
            headers={'Content-Type': 'application/json'}
        )
        with urllib.request.urlopen(req, timeout=10) as resp:
            result = resp.read().decode('utf-8')
            logger.info(f"报警消息发送成功: {result}")
    except Exception as e:
        logger.error(f"报警消息发送失败: {e}")


UPSERT_SQL = f"""
INSERT INTO `{TABLE_NAME}` (
    城市, 区域, 锁定状态, 合同名称, 合同编号, 合同状态, 甲方, 乙方,
    签署方式, 剩余打印次数, 关联订单编号, 对应订单状态,
    添加人, 添加人姓名, 添加人电话, 添加时间, 添加日期, 添加月份,
    是否本月, 是否MLS合同, 是否有效, 同步日期
) VALUES (
    %(城市)s, %(区域)s, %(锁定状态)s, %(合同名称)s, %(合同编号)s, %(合同状态)s,
    %(甲方)s, %(乙方)s, %(签署方式)s, %(剩余打印次数)s, %(关联订单编号)s,
    %(对应订单状态)s, %(添加人)s, %(添加人姓名)s, %(添加人电话)s,
    %(添加时间)s, %(添加日期)s, %(添加月份)s, %(是否本月)s, %(是否MLS合同)s,
    %(是否有效)s, %(同步日期)s
)
ON DUPLICATE KEY UPDATE
    城市=VALUES(城市), 区域=VALUES(区域), 锁定状态=VALUES(锁定状态),
    合同名称=VALUES(合同名称), 合同状态=VALUES(合同状态), 甲方=VALUES(甲方),
    乙方=VALUES(乙方), 签署方式=VALUES(签署方式), 剩余打印次数=VALUES(剩余打印次数),
    关联订单编号=VALUES(关联订单编号), 对应订单状态=VALUES(对应订单状态),
    添加人=VALUES(添加人), 添加人姓名=VALUES(添加人姓名), 添加人电话=VALUES(添加人电话),
    添加时间=VALUES(添加时间), 添加日期=VALUES(添加日期), 添加月份=VALUES(添加月份),
    是否本月=VALUES(是否本月), 是否MLS合同=VALUES(是否MLS合同),
    是否有效=VALUES(是否有效), 同步日期=VALUES(同步日期)
"""


def upsert_rows(conn, rows: list[dict]) -> int:
    if not rows:
        return 0
    with conn.cursor() as cur:
        cur.executemany(UPSERT_SQL, rows)
    conn.commit()
    return len(rows)


# ───────────────────────── 主流程 ─────────────────────────
def main():
    start_time = time.time()
    today = datetime.date.today()
    logger.info(f"========== 招商合同同步开始 {today} ==========")

    # Step 1: 通过 MCP 调用生成 Excel
    logger.info("Step 1: 调用 MCP investment_contract 工具...")
    excel_paths, failed_cities = asyncio.run(call_mcp_tool())

    # Step 2: 读取 Excel
    logger.info(f"Step 2: 读取 {len(excel_paths)} 个 Excel 文件...")
    raw_list = read_excel_rows(excel_paths)

    if not raw_list:
        logger.warning("⚠️ 无数据，退出")
        send_alert("招商合同同步异常", "MCP 未返回任何有效数据，同步中止。请检查 MCP 服务状态。")
        return

    # Step 3: 转换为标准行格式
    logger.info("Step 3: 转换数据格式...")
    rows = build_rows(raw_list)

    # Step 4: 连接数据库，对比差异
    logger.info("Step 4: 连接数据库并对比差异...")
    conn = pymysql.connect(**DB_CONFIG)
    try:
        # 确保主表和变更日志表存在
        create_main_table(conn)
        create_changelog_table(conn)

        # 获取数据库现存合同
        db_contracts = get_db_contracts(conn)
        logger.info(f"数据库现存: {len(db_contracts)} 条")

        # 构建 Excel 合同编号集合
        excel_contracts = {r["合同编号"] for r in rows}
        logger.info(f"Excel 合同: {len(excel_contracts)} 条")

        # ────── 安全防护检查 ──────
        db_only = {k: v for k, v in db_contracts.items() if k not in excel_contracts}
        db_total = len(db_contracts)
        delete_count = len(db_only)
        delete_ratio = delete_count / db_total if db_total > 0 else 0

        # 检查是否触发安全阈值
        safety_violations = []
        if delete_count > SAFETY_THRESHOLD_DELETE_COUNT:
            safety_violations.append(f"待删除数量 {delete_count} > 阈值 {SAFETY_THRESHOLD_DELETE_COUNT}")
        if delete_ratio > SAFETY_THRESHOLD_DELETE_RATIO:
            safety_violations.append(f"待删除比例 {delete_ratio:.1%} > 阈值 {SAFETY_THRESHOLD_DELETE_RATIO:.0%}")
        if len(excel_paths) < SAFETY_MIN_EXCEL_CITIES:
            safety_violations.append(f"成功导出城市 {len(excel_paths)} < 最低要求 {SAFETY_MIN_EXCEL_CITIES}")
        if len(raw_list) < SAFETY_MIN_EXCEL_ROWS:
            safety_violations.append(f"Excel 总行数 {len(raw_list)} < 最低要求 {SAFETY_MIN_EXCEL_ROWS}")

        if safety_violations:
            # 数据异常，中止删除操作
            alert_msg = (
                f"🔴 招商合同同步异常 — 已自动中止删除操作\n\n"
                f"📅 同步日期: {today}\n"
                f"📊 数据库现有: {db_total} 条\n"
                f"📄 Excel 导出: {len(excel_contracts)} 条\n"
                f"🗑️  待删除: {delete_count} 条 ({delete_ratio:.1%})\n"
                f"✅ 成功城市: {len(excel_paths)} 个\n"
                f"❌ 失败城市: {len(failed_cities)} 个\n\n"
                f"⚠️ 触发安全阈值:\n"
                + "\n".join(f"  • {v}" for v in safety_violations)
                + f"\n\n🔍 可能原因: MCP investment_contract 接口部分城市返回空数据\n"
                f"🛡️  已中止删除，数据库保持不变"
            )
            logger.error(f"🛡️  安全防护触发！同步中止:\n" + "\n".join(f"  {v}" for v in safety_violations))
            send_alert("招商合同同步异常 — 已中止", alert_msg)
            return

        # --- 删除: DB有但Excel没有的 ---
        if db_only:
            logger.info(f"发现需删除: {delete_count} 条 → 记录变更日志")
            for cno, info in db_only.items():
                logger.info(f"  删除: {cno} | {info['城市']} | {info['合同名称']}")
            log_changelog_deletions(conn, today, db_only)
            deleted = delete_removed_contracts(conn, set(db_only.keys()))
            logger.info(f"已删除 {deleted} 条合同")
        else:
            logger.info("无需删除的合同")

        # --- 新增 & 更新: 记录变更日志 ---
        new_count, update_count = log_changelog_upserts(conn, today, rows, db_contracts)

        # --- 汇总 ---
        logger.info(
            f"变更统计 → 新增: {new_count}, 更新: {update_count}, 删除: {len(db_only)}"
        )

        # Step 5: 执行 UPSERT
        logger.info("Step 5: UPSERT 写入 MySQL...")
        total = upsert_rows(conn, rows)
        logger.info(f"✅ UPSERT 成功，共 {total} 条")

        # Step 6: 验证数据完全对齐
        cur = conn.cursor()
        cur.execute(f"SELECT COUNT(*) FROM `{TABLE_NAME}`")
        final_count = cur.fetchone()[0]
        if final_count == len(excel_contracts):
            logger.info(
                f"✅ 数据完全对齐: 数据库 {final_count} = Excel {len(excel_contracts)}"
            )
        else:
            logger.warning(
                f"⚠️ 数据未完全对齐: 数据库 {final_count} vs Excel {len(excel_contracts)}"
            )

        elapsed = time.time() - start_time
        logger.info(
            f"========== 同步完成，总记录 {total} 条，新增 {new_count}、"
            f"更新 {update_count}、删除 {len(db_only)}，耗时 {elapsed:.1f}s =========="
        )

        # 返回结果摘要供外部调用
        return {
            "total": total,
            "new": new_count,
            "updated": update_count,
            "deleted": len(db_only),
            "elapsed": elapsed,
            "final_count": final_count,
        }
    finally:
        conn.close()


if __name__ == "__main__":
    main()
