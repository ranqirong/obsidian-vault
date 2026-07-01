#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
招商加盟合同手动同步 - 2026-06-01
使用"是否本月"特殊规则：1号时上个月合同为"是"
"""

import os
import sys
import json
import datetime
import xlrd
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

def get_region(city, adder_name):
    guangzhou_panyu = {"肖勇", "李志毅", "黄泳钊", "彭世柱", "莫文亮"}
    guangzhou_haibai = {"何荣深", "代永远", "黄文广"}
    
    if "广州" in city:
        if adder_name in guangzhou_panyu:
            return "广州番禺"
        elif adder_name in guangzhou_haibai:
            return "广州海白"
        return "广州其他"
    return city

def parse_adder(raw):
    if not raw:
        return "", ""
    parts = str(raw).strip().split("/")
    return parts[0].strip(), parts[1].strip() if len(parts) > 1 else ""

def read_excel(excel_path):
    """读取Excel文件（支持xls和xlsx）"""
    if not excel_path or not os.path.exists(excel_path):
        return []
    
    # 检查文件头判断格式
    with open(excel_path, 'rb') as f:
        header = f.read(4)
    
    # 检查是否是JSON错误响应
    if header == b'{"ms':
        print(f"  ⚠️ 无数据")
        return []
    
    is_xls = (header == bytes.fromhex('d0cf11e0'))
    
    if is_xls:
        # 旧版 .xls 格式，使用 xlrd
        wb = xlrd.open_workbook(excel_path)
        ws = wb.sheet_by_index(0)
        headers = ws.row_values(0)
        rows = []
        for row_idx in range(1, ws.nrows):
            row_values = ws.row_values(row_idx)
            rows.append(dict(zip(headers, row_values)))
        return rows
    else:
        # 新版 .xlsx 格式
        wb = openpyxl.load_workbook(excel_path)
        ws = wb.active
        headers = [c.value for c in ws[1]]
        rows = []
        for row in ws.iter_rows(min_row=2, values_only=True):
            rows.append(dict(zip(headers, row)))
        return rows

def build_rows(raw_list, today, city_name):
    """转换数据格式"""
    today_ym = today.strftime("%Y年%m月")
    
    # 计算上个月的年月字符串
    if today.month == 1:
        last_month_ym = f"{today.year - 1}年12月"
    else:
        last_month_ym = f"{today.year}年{today.month - 1:02d}月"
    
    is_first_day = today.day == 1
    
    print(f"  今天是{today.day}号，上月={last_month_ym}，本月={today_ym}")
    print(f"  是否本月规则: 1号时上月合同=1，当月1号合同=0")
    
    result = []
    for item in raw_list:
        try:
            adder_raw = str(item.get("创建人", "") or "")
            adder_name, adder_phone = parse_adder(adder_raw)
            contract_name = str(item.get("合同名称", "") or "")
            status = str(item.get("合同状态", "") or "")
            
            add_time_raw = item.get("创建时间")
            add_date = None
            add_month = ""
            is_this_month = 0
            add_time_str = None
            
            if add_time_raw:
                try:
                    # 处理字符串日期格式
                    time_str = str(add_time_raw).strip()
                    if ' ' in time_str:
                        # 有时间的格式: 2022-10-17 10:30:00
                        dt = datetime.datetime.strptime(time_str[:19], "%Y-%m-%d %H:%M:%S")
                    elif '-' in time_str:
                        # 只有日期: 2022-10-17
                        dt = datetime.datetime.strptime(time_str, "%Y-%m-%d")
                    else:
                        dt = None
                    
                    if dt:
                        add_time_str = dt.strftime("%Y-%m-%d %H:%M:%S")
                        add_date = dt.date()
                        add_month = dt.strftime("%Y年%m月")
                    
                    # 是否本月特殊规则
                    if is_first_day:
                        if add_month == last_month_ym:
                            is_this_month = 1  # 上月合同
                        elif add_month == today_ym and add_date.day == 1:
                            is_this_month = 0  # 当月1号合同不计入
                        else:
                            is_this_month = 0
                    else:
                        is_this_month = 1 if add_month == today_ym else 0
                except:
                    pass
            
            result.append({
                "城市": city_name,
                "区域": get_region(city_name, adder_name),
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
                "是否MLS合同": 1 if contract_name and "mls" in contract_name.lower() else 0,
                "是否有效": 1 if status in ("审核通过", "已签署") else 0,
                "同步日期": today,
            })
        except Exception as e:
            print(f"  数据行处理异常: {e}")
    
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
    print(f"========== 招商合同同步 {today} ==========")
    
    # 查找已导出的Excel文件
    data_dir = "/root/.openclaw/workspace/mcp-server-yjzf"
    excel_files = []
    
    if os.path.exists(data_dir):
        for f in os.listdir(data_dir):
            if f.endswith("_招商加盟合同.xlsx") and today.strftime("%Y-%m-%d") in f:
                excel_files.append(os.path.join(data_dir, f))
    
    if not excel_files:
        print(f"未找到今天的导出文件，请先用 yjzf_mcp 导出各城市合同")
        print(f"导出目录: {data_dir}")
        return
    
    print(f"找到 {len(excel_files)} 个导出文件")
    
    all_rows = []
    for excel_path in excel_files:
        filename = os.path.basename(excel_path)
        print(f"\n处理: {filename}")
        
        # 从文件名提取城市名称
        city_name = "未知"
        if "_" in filename:
            parts = filename.split("_")
            if len(parts) >= 3:
                city_name = parts[2]  # 格式: 日期_时间_城市名_招商加盟合同.xlsx
        
        raw_data = read_excel(excel_path)
        print(f"  读取到 {len(raw_data)} 条原始数据")
        rows = build_rows(raw_data, today, city_name)
        all_rows.extend(rows)
        print(f"  转换后 {len(rows)} 条")
    
    print(f"\n总共 {len(all_rows)} 条合同数据")
    
    if not all_rows:
        print("无数据，退出")
        return
    
    # 统计是否本月
    this_month_count = sum(1 for r in all_rows if r["是否本月"] == 1)
    print(f"\n是否本月=1 的合同数: {this_month_count}")
    
    # 连接数据库并写入
    print("\n写入数据库...")
    conn = pymysql.connect(**DB_CONFIG)
    try:
        count = upsert_to_db(conn, all_rows)
        print(f"✅ 成功写入 {count} 条数据")
    finally:
        conn.close()
    
    print(f"\n========== 同步完成 ==========")

if __name__ == "__main__":
    main()
