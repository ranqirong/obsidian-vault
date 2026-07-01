#!/usr/bin/env python3
"""
更新 ods_city_flow_data 表结构，添加所有字段
"""
import pymysql

DB_CONFIG = {
    "host": "uclaw-db.yjzf.com",
    "port": 3306,
    "user": "ranqirong",
    "password": "ranqirong123",
    "database": "youju_data",
    "charset": "utf8mb4",
}

# Excel 表头对应的字段
COLUMNS = [
    ("城市", "VARCHAR(100)"),
    ("二手房_活跃用户数", "BIGINT"),
    ("二手房_新增平台商机数", "BIGINT"),
    ("二手房_新增经纪人客户数", "BIGINT"),
    ("二手房_新增带看客户数", "BIGINT"),
    ("二手房_新增成交数", "BIGINT"),
    ("租房_活跃用户数", "BIGINT"),
    ("租房_新增平台商机数", "BIGINT"),
    ("租房_新增经纪人客户数", "BIGINT"),
    ("租房_新增带看客户数", "BIGINT"),
    ("租房_新增成交数", "BIGINT"),
    ("新房_活跃用户数", "BIGINT"),
    ("新房_新增平台商机数", "BIGINT"),
    ("新房_新增经纪人客户数", "BIGINT"),
    ("新房_新增带看客户数", "BIGINT"),
    ("新房_新增成交数", "BIGINT"),
]

def sanitize(name: str) -> str:
    """清理字段名"""
    return name.replace(' ', '_').replace('-', '_').replace('/', '_')

def update_schema():
    conn = pymysql.connect(**DB_CONFIG)
    cursor = conn.cursor()
    
    # 获取现有字段
    cursor.execute("SHOW COLUMNS FROM ods_city_flow_data")
    existing = [row[0] for row in cursor.fetchall()]
    
    print(f"[INFO] 现有字段: {existing}")
    
    # 添加新字段
    for col_name, col_type in COLUMNS:
        safe_name = sanitize(col_name)
        if safe_name not in existing:
            sql = f"ALTER TABLE ods_city_flow_data ADD COLUMN `{safe_name}` {col_type} COMMENT '{col_name}'"
            try:
                cursor.execute(sql)
                print(f"[SUCCESS] 添加字段: {safe_name} ({col_type})")
            except Exception as e:
                print(f"[ERROR] 添加字段失败 {safe_name}: {e}")
        else:
            print(f"[SKIP] 字段已存在: {safe_name}")
    
    conn.commit()
    
    # 显示最终表结构
    cursor.execute("SHOW COLUMNS FROM ods_city_flow_data")
    print("\n[INFO] 最终表结构:")
    for row in cursor.fetchall():
        print(f"  - {row[0]}: {row[1]}")
    
    cursor.close()
    conn.close()
    print("\n[SUCCESS] 表结构更新完成")

if __name__ == "__main__":
    update_schema()
