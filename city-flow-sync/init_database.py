#!/usr/bin/env python3
"""
初始化城市流量数据同步数据库表结构
"""
import pymysql
import sys

# 数据库配置
DB_CONFIG = {
    'host': 'uclaw-db.yjzf.com',
    'port': 3306,
    'user': 'ranqirong',
    'password': 'ranqirong123',
    'database': 'youju_data',
    'charset': 'utf8mb4'
}

# 建表SQL
CREATE_MAIN_TABLE_SQL = """
CREATE TABLE IF NOT EXISTS ods_city_flow_data (
    id BIGINT AUTO_INCREMENT PRIMARY KEY COMMENT '自增主键',
    pt VARCHAR(14) NOT NULL COMMENT '分区字段，格式yyyyMMdd000000，当月最后一天',
    city_code VARCHAR(50) COMMENT '城市编码',
    city_name VARCHAR(100) COMMENT '城市名称',
    -- 动态字段将由首次数据导入时自动创建
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    INDEX idx_pt (pt),
    INDEX idx_city_code (city_code),
    INDEX idx_pt_city (pt, city_code)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='直营城市流量数据表';
"""

CREATE_SYNC_LOG_TABLE_SQL = """
CREATE TABLE IF NOT EXISTS sync_log (
    id BIGINT AUTO_INCREMENT PRIMARY KEY COMMENT '自增主键',
    sync_type VARCHAR(50) NOT NULL COMMENT '同步类型：FULL/INCREMENTAL',
    sync_month VARCHAR(6) NOT NULL COMMENT '同步月份，格式yyyyMM',
    pt VARCHAR(14) NOT NULL COMMENT '分区字段值',
    status VARCHAR(20) NOT NULL COMMENT '状态：SUCCESS/FAILED/RUNNING',
    start_time TIMESTAMP NOT NULL COMMENT '开始时间',
    end_time TIMESTAMP NULL COMMENT '结束时间',
    duration_seconds INT COMMENT '执行耗时(秒)',
    row_count INT COMMENT '同步行数',
    file_path VARCHAR(500) COMMENT 'Excel文件路径',
    error_message TEXT COMMENT '错误信息',
    check_result VARCHAR(20) COMMENT '校验结果：PASS/FAIL',
    check_details TEXT COMMENT '校验详情',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    INDEX idx_sync_month (sync_month),
    INDEX idx_status (status),
    INDEX idx_created_at (created_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='数据同步日志表';
"""

def init_database():
    """初始化数据库表"""
    try:
        # 连接数据库
        conn = pymysql.connect(**DB_CONFIG)
        cursor = conn.cursor()
        
        print("[INFO] 数据库连接成功")
        
        # 创建主表
        cursor.execute(CREATE_MAIN_TABLE_SQL)
        print("[INFO] 主表 ods_city_flow_data 创建成功（或已存在）")
        
        # 创建同步日志表
        cursor.execute(CREATE_SYNC_LOG_TABLE_SQL)
        print("[INFO] 同步日志表 sync_log 创建成功（或已存在）")
        
        conn.commit()
        cursor.close()
        conn.close()
        
        print("[SUCCESS] 数据库初始化完成")
        return True
        
    except Exception as e:
        print(f"[ERROR] 数据库初始化失败: {e}")
        return False

if __name__ == '__main__':
    success = init_database()
    sys.exit(0 if success else 1)
