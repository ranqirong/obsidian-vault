#!/usr/bin/env python3
import pymysql

conn = pymysql.connect(
    host='uclaw-db.yjzf.com', port=3306,
    user='ranqirong', password='ranqirong123',
    database='youju_data', charset='utf8mb4'
)
cur = conn.cursor()

# 城市分布
cur.execute("SELECT `城市`, COUNT(*) as cnt FROM ods_franchising_agreement_da GROUP BY `城市` ORDER BY cnt DESC LIMIT 20")
rows = cur.fetchall()
print('=== 城市分布 (前20) ===')
for r in rows:
    print(f'  城市=[{r[0]}] 数量={r[1]}')

# 区域分布
print()
cur.execute("SELECT `区域`, COUNT(*) as cnt FROM ods_franchising_agreement_da GROUP BY `区域` ORDER BY cnt DESC LIMIT 20")
rows = cur.fetchall()
print('=== 区域分布 (前20) ===')
for r in rows:
    print(f'  区域=[{r[0]}] 数量={r[1]}')

# 空值统计
print()
cur.execute("SELECT COUNT(*) as total, SUM(CASE WHEN `城市` IS NULL OR `城市` = '' THEN 1 ELSE 0 END) as empty_city, SUM(CASE WHEN `区域` IS NULL OR `区域` = '' THEN 1 ELSE 0 END) as empty_region FROM ods_franchising_agreement_da")
row = cur.fetchone()
print(f'总记录: {row[0]}, 城市为空: {row[1]}, 区域为空: {row[2]}')

# 最近5条记录
print()
cur.execute("SELECT id, `城市`, `区域`, `添加人姓名`, `添加时间`, `同步日期` FROM ods_franchising_agreement_da ORDER BY id DESC LIMIT 10")
rows = cur.fetchall()
print('=== 最近10条记录 ===')
for r in rows:
    print(f'  id={r[0]} 城市=[{r[1]}] 区域=[{r[2]}] 添加人=[{r[3]}] 时间={r[4]} 同步={r[5]}')

# 最近同步日期
print()
cur.execute("SELECT DISTINCT `同步日期` FROM ods_franchising_agreement_da ORDER BY `同步日期` DESC LIMIT 5")
rows = cur.fetchall()
print('=== 最近同步日期 ===')
for r in rows:
    print(f'  {r[0]}')

cur.close()
conn.close()
