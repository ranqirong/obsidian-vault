#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
招商加盟合同手动同步脚本 - 使用 yjzf_mcp 工具
2026-06-01 更新：支持"是否本月"字段特殊规则
"""

import os
import sys
import json
import datetime
import subprocess
import openpyxl
import pymysql

# 数据库配置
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

# 直营城市列表
CITIES = [
    {"branchId": "1066071935162835072", "cityCode": "620100", "branchName": "优居兰州（西区）"},
    {"branchId": "1184678111533654144", "cityCode": "620100", "branchName": "优居兰州（东区）"},
    {"branchId": "746167369556566144", "cityCode": "110100", "branchName": "优居北京"},
    {"branchId": "638814915786186880", "cityCode": "530100", "branchName": "优居昆明"},
    {"branchId": "763296507056627840", "cityCode": "532900", "branchName": "优居大理"},
    {"branchId": "1471700010832810112", "cityCode": "530600", "branchName": "优居镇雄县"},
    {"branchId": "654659435517976704", "cityCode": "610400", "branchName": "惠房咸阳"},
    {"branchId": "638814273034264704", "cityCode": "520100", "branchName": "优居贵阳"},
    {"branchId": "642829776165806208", "cityCode": "520300", "branchName": "优居遵义"},
    {"branchId": "1268294145817239680", "cityCode": "520300", "branchName": "优居习水县"},
    {"branchId": "640664673391747200", "cityCode": "430700", "branchName": "优居常德"},
    {"branchId": "642830532998602880", "cityCode": "430400", "branchName": "优居衡阳"},
    {"branchId": "635549166858170496", "cityCode": "510700", "branchName": "优居绵阳"},
    {"branchId": "638817112007647360", "cityCode": "511900", "branchName": "优居巴中"},
    {"branchId": "752245813734285440", "cityCode": "510500", "branchName": "优居泸州"},
    {"branchId": "593372592860440704", "cityCode": "440100", "branchName": "优居广州"},
    {"branchId": "620691405108441216", "cityCode": "440600", "branchName": "优居佛山"},
    {"branchId": "1432098607051362432", "cityCode": "440300", "branchName": "优居深圳"},
    {"branchId": "608133917234483328", "cityCode": "500100", "branchName": "优居重庆"},
    {"branchId": "638816108872736896", "cityCode": "150400", "branchName": "优居赤峰"},
    {"branchId": "805527508834640000", "cityCode": "150500", "branchName": "优居通辽"},
    {"branchId": "622868403243217024", "cityCode": "450100", "branchName": "优居南宁"},
    {"branchId": "635548171130400896", "cityCode": "450200", "branchName": "优居柳州"},
    {"branchId": "638815522236407936", "cityCode": "450300", "branchName": "优居桂林"},
]

# 广州区域划分
GUANGZHOU_PANYU = {"肖勇", "李志毅", "黄泳钊", "彭世柱", "莫文亮"}
GUANGZHOU_HAIBAI = {"何荣深", "代永远", "黄文广"}

def get_region(city, adder_name):
    if "广州" in city:
        if adder_name in GUANGZHOU_PANYU:
            return "广州番禺"
        elif adder_name in GUANGZHOU_HAIBAI:
            return "广州海白"
        return "广州其他"
    return city

def parse_adder(raw):
    if not raw:
        return "", ""
    parts = str(raw).strip().split("/")
    return parts[0].strip(), parts[1].strip() if len(parts) > 1 else ""

def is_mls(name):
    return 1 if name and "mls" in name.lower() else 0

def is_valid(status):
    return 1 if status in ("审核通过", "已签署") else 0

def call_investment_contract(branch_id, city_code, branch_name):
    """调用 yjzf_mcp 导出合同"""
    cmd = [
        "openclaw", "yjzf_mcp", "call", "investment_contract",
        json.dumps({"branchId": branch_id, "cityCode": city_code, "branchName": branch_name})
    ]
    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.returncode != 0:
        print(f"导出失败 {branch_name}: {result.stderr}")
        return None
    # 解析文件路径
    for line in result.stdout.split("\n"):
        if "文件路径:" in line:
            return line.split("文件路径:")[1].strip()
    return None

def read_excel(excel_path):
    """读取Excel文件"""
    if not excel_path or not os.path.exists(excel_path):
        return []
    wb = openpyxl.load_workbook(excel_path)
    ws = wb.active
    headers = [c.value for c in ws[1]]
    rows = []
    for row in ws.iter_rows(min_row=2, values_only=True):
        rows.append(dict(zip(headers, row)))
    return rows

def build_rows(raw_list, today):
    """转换数据格式，应用"是否本月"特殊规则"""
    today_ym = today.strftime("%Y年%m月")
    
    # 计算上个月的年月字符串
    if today.month == 1:
        last_month_ym = f"{today.year - 1}年12月"
    else:
        last_month_ym = f"{today.year}年{today.month - 1:02d}月"
    
    is_first_day = today.day == 1
    
    result = []
    for item in raw_list:
        try:
            adder_raw = str(item.get("添加人", "") or "")
            adder_name, adder_phone = parse_adder(adder_raw)
            city = str(item.get("城市", "") or "")
            contract_name = str(item.get("合同名称", "") or "")
            status = str(item.get("合同状态", "") or "")
            
            add_time_raw = item.get("添加时间")
            add_date = None
            add_month = ""
            is_this_month = 0
            add_time_str = None
            
            if add_time_raw:
                try:
                    dt = add_time_raw if isinstance(add_time_raw, datetime.datetime) \
                        else datetime.datetime.strptime(str(add_time_raw)[:19], "%Y-%m-%d %H:%M:%S")
                    add_time_str = dt.strftime("%Y-%m-%d %H:%M:%S")
                    add_date = dt.date()
                    add_month = dt.strftime("%Y年%m月")
                    
                    # 是否本月特殊规则
                    if is_first_day:
                        # 1号：上个月合同为"是"，当月1号合同为"否"
                        if add_month == last_month_ym:
                            is_this_month = 1
                        elif add_month == today_ym and add_date.day == 1:
                            is_this_month = 0
                        else:
                            is_this_month = 0
                    else:
                        # 2号及以后：正常逻辑
                        is_this_month = 1 if add_month == today_ym else 0
                except:
                    pass
            
            result.append({
                "城市": city,
                "区域": get_region(city, adder_name),
                "锁定状态": str(item.get("锁定状态", "") or ""),
                "合同名称": contract_name,
                "合同编号": str(item.get("合同编号", "") or ""),
                "合同状态": status,
                "甲方": str(item.get("甲方", "") or ""),
                "乙方": str(item.get("乙方", "") or ""),
                "签署方式": str(item.get("签署方式", "") or ""),
                "剩余打印次数": int(item.get("剩余打印次数") or 0),
                "关联订单编号": str(item.get("关联订单编号", "") or ""),
                "对应订单状态": str(item.get("对应订单状态", "") or ""),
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
            print(f"数据行处理异常: {e}")
    
    return result

def upsert_to_db(conn, rows):
    """批量插入/更新数据库"""
    if not rows:
        return 0
    
    sql = f"""
    INSERT INTO `{TABLE_NAME}` (
        城市, 区域, 锁定状态, 合同名称, 合同编号, 合同状态, 甲方, 乙方,
        签署方式, 剩余打印次数, 关联订单编号, 对应订单状态, 添加人,
        添加人姓名, 添加人电话, 添加时间, 添加日期, 添加月份, 是否本月,
        是否MLS合同, 是否有效, 同步日期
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
    
    with conn.cursor() as cur:
        cur.executemany(sql, rows)
    conn.commit()
    return len(rows)

def main():
    today = datetime.date.today()
    print(f"========== 招商合同手动同步开始 {today} ==========")
    print(f"今天是{today.day}号，应用'是否本月'特殊规则: {'是' if today.day == 1 else '否'}")
    
    all_rows = []
    
    # 导出每个城市的合同
    for city in CITIES:
        print(f"\n导出: {city['branchName']}...")
        excel_path = call_investment_contract(
            city["branchId"], city["cityCode"], city["branchName"]
        )
        if excel_path:
            raw_data = read_excel(excel_path)
            print(f"  读取到 {len(raw_data)} 条数据")
            rows = build_rows(raw_data, today)
            all_rows.extend(rows)
            # 删除临时文件
            try:
                os.remove(excel_path)
            except:
                pass
        else:
            print(f"  导出失败")
    
    print(f"\n总共收集到 {len(all_rows)} 条合同数据")
    
    if not all_rows:
        print("无数据，退出")
        return
    
    # 连接数据库并写入
    print("\n连接数据库...")
    conn = pymysql.connect(**DB_CONFIG)
    try:
        count = upsert_to_db(conn, all_rows)
        print(f"✅ 成功写入 {count} 条数据到数据库")
    finally:
        conn.close()
    
    print(f"========== 同步完成 ==========")

if __name__ == "__main__":
    main()