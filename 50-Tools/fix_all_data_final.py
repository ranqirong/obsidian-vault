# 读取原报告
with open('/root/.openclaw/workspace/述职报告_2026年5月_冉启荣_完整版_最终v3.html', 'r', encoding='utf-8') as f:
    lines = f.readlines()

print("=== 开始全面数据修正 ===")

# 逐行修正
new_lines = []
for i, line in enumerate(lines):
    # 1. MAU完成值：757.3万 → 935.5万
    if '757.3万' in line and 'annual-current' in line:
        line = line.replace('757.3万', '935.5万')
        print(f"行{i+1}: MAU完成值 757.3万 → 935.5万")
    
    # 2. MAU时间进度：33.3% → 41.7%
    if '时间进度 33.3%' in line:
        line = line.replace('时间进度 33.3%', '时间进度 41.7%')
        print(f"行{i+1}: MAU时间进度 33.3% → 41.7%")
    
    # 3. 优客币消耗：1087.3万 → 1591.12万
    if '1087.3万' in line:
        line = line.replace('1087.3万', '1591.12万')
        print(f"行{i+1}: 优客币消耗 1087.3万 → 1591.12万")
    
    # 4. 优客币进度：21.75% → 31.82%
    if '年度进度 21.75%' in line:
        line = line.replace('年度进度 21.75%', '年度进度 31.82%')
        print(f"行{i+1}: 优客币进度 21.75% → 31.82%")
    
    # 5. IM响应率：39.90% → 41.16%
    if '39.90%' in line and 'IM' in ''.join(lines[max(0,i-3):i+1]):
        line = line.replace('39.90%', '41.16%')
        print(f"行{i+1}: IM响应率 39.90% → 41.16%")
    
    # 6. IM响应率进度：79.8% → 82.32%
    if '完成率 79.8%' in line:
        line = line.replace('完成率 79.8%', '完成率 82.32%')
        print(f"行{i+1}: IM响应率进度 79.8% → 82.32%")
    
    # 7. 业主绑定率：11.35% → 12.96%
    if '11.35%' in line and '业主绑定率' in ''.join(lines[max(0,i-3):i+1]):
        line = line.replace('11.35%', '12.96%')
        print(f"行{i+1}: 业主绑定率 11.35% → 12.96%")
    
    # 8. 业主绑定率进度：28.38% → 32.4%
    if '完成率 28.38%' in line:
        line = line.replace('完成率 28.38%', '完成率 32.4%')
        print(f"行{i+1}: 业主绑定率进度 28.38% → 32.4%")
    
    # 9. 商机量：48.8万 → 63.11万
    if '48.8万' in line and '商机量' in ''.join(lines[max(0,i-3):i+1]):
        line = line.replace('48.8万', '63.11万')
        print(f"行{i+1}: 商机量 48.8万 → 63.11万")
    
    # 10. 商机量进度：28.22% → 36.48%
    if '进度 28.22%' in line:
        line = line.replace('进度 28.22%', '进度 36.48%')
        print(f"行{i+1}: 商机量进度 28.22% → 36.48%")
    
    new_lines.append(line)

# 保存
with open('/root/.openclaw/workspace/述职报告_2026年5月_冉启荣_完整版_数据全修正.html', 'w', encoding='utf-8') as f:
    f.writelines(new_lines)

print(f"\n=== 修正完成 ===")
print(f"新文件: 述职报告_2026年5月_冉启荣_完整版_数据全修正.html")
