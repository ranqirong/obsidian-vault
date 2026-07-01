#!/usr/bin/env python3
"""
单月数据同步脚本
"""
import sys
import pymysql
import openpyxl
import calendar
from pathlib import Path

DB_CONFIG = {
    "host": "uclaw-db.yjzf.com",
    "port": 3306,
    "user": "ranqirong",
    "password": "ranqirong123",
    "database": "youju_data",
    "charset": "utf8mb4",
}

def sync_month(excel_path: str, year: int, month: int):
    """同步单月数据"""
    # 计算 pt
    last_day = calendar.monthrange(year, month)[1]
    pt = f"{year}{month:02d}{last_day:02d}000000"
    sync_month = f"{year}{month:02d}"
    
    print(f"[INFO] 同步月份: {sync_month}, pt: {pt}")
    print(f"[INFO] Excel文件: {excel_path}")
    
    # 读取 Excel
    wb = openpyxl.load_workbook(excel_path, data_only=True)
    ws = wb.active
    
    headers = [cell.value for cell in ws[1]]
    print(f"[INFO] 字段数: {len(headers)}")
    
    # 读取数据
    data = []
    for row in ws.iter_rows(min_row=2, values_only=True):
        row_dict = {}
        for i, header in enumerate(headers):
            if header:
                row_dict[header] = row[i] if i < len(row) else None
        data.append(row_dict)
    
    print(f"[INFO] 数据行数: {len(data)}")
    wb.close()
    
    # 连接数据库
    conn = pymysql.connect(**DB_CONFIG)
    cursor = conn.cursor()
    
    # 删除旧数据
    cursor.execute("DELETE FROM ods_city_flow_data WHERE pt = %s", (pt,))
    deleted = cursor.rowcount
    print(f"[INFO] 删除旧数据: {deleted} 行")
    
    # 插入新数据
    columns = ['pt'] + [h for h in headers if h]
    placeholders = ', '.join(['%s'] * len(columns))
    
    rows_to_insert = []
    for row in data:
        values = [pt]
        for header in headers:
            if header:
                values.append(row.get(header))
        rows_to_insert.append(values)
    
    sql = f"INSERT INTO ods_city_flow_data ({', '.join([f'`{c}`' for c in columns])}) VALUES ({placeholders})"
    cursor.executemany(sql, rows_to_insert)
    inserted = len(rows_to_insert)
    
    conn.commit()
    
    # 记录同步日志
    cursor.execute("""
        INSERT INTO sync_log (sync_type, sync_month, pt, status, start_time, end_time, row_count, file_path, check_result)
        VALUES ('FULL', %s, %s, 'SUCCESS', NOW(), NOW(), %s, %s, 'PASS')
    """, (sync_month, pt, inserted, excel_path))
    
    conn.commit()
    cursor.close()
    conn.close()
    
    print(f"[SUCCESS] 同步完成: {inserted} 行")
    return inserted

if __name__ == "__main__":
    if len(sys.argv) != 4:
        print("Usage: python sync_single_month.py <excel_path> <year> <month>")
        sys.exit(1)
    
    excel_path = sys.argv[1]
    year = int(sys.argv[2])
    month = int(sys.argv[3])
    
    sync_month(excel_path, year, month)
