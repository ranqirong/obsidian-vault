#!/usr/bin/env python3
"""
业务策略中心目录增量学习脚本 - 云端适配版
- 从指定目录学习新增或变更的文件
- 高/中/低优先级分类学习
- 输出学习摘要供通知使用
- 云端版本：使用本地目录而非微盘同步目录
"""
import os
import sys
import subprocess
import hashlib
import zipfile
from xml.etree import ElementTree as ET

# 云端适配路径
SOURCE_DIR = "/root/.openclaw/workspace/business-strategy-files"  # 需要手动上传或同步文件到此目录
OUTPUT_DIR = "/root/.openclaw/workspace/Claw/.learning_output"
MANIFEST    = os.path.join(OUTPUT_DIR, "_learned_manifest.txt")

EXTENSIONS = ['.pptx', '.pdf', '.docx', '.xlsx']


def get_source_files():
    """获取源文件列表"""
    if not os.path.exists(SOURCE_DIR):
        print(f"警告：源目录不存在 {SOURCE_DIR}")
        print("请手动上传文件到该目录，或配置文件同步")
        return []
    
    result = subprocess.run(
        f"find '{SOURCE_DIR}' -type f \\( -name '*.pptx' -o -name '*.pdf' -o -name '*.docx' -o -name '*.xlsx' \")",
        shell=True, capture_output=True, text=True
    )
    return [f.strip() for f in result.stdout.strip().split('\n') if f.strip()]


def get_learned_names():
    result = subprocess.run(['find', OUTPUT_DIR, '-name', '*.md', '-type', 'f'],
                            capture_output=True, text=True)
    return {os.path.basename(f.strip()) for f in result.stdout.strip().split('\n') if f.strip()}


def to_learn_name(source_path):
    rel = source_path.replace(SOURCE_DIR + '/', '')
    parts = rel.split('/')
    if len(parts) < 2:
        return None
    category = parts[0]
    filename = parts[-1]
    ext = os.path.splitext(filename)[1].lower().lstrip('.')
    middle = '_'.join(parts[1:-1])
    return f"{ext}_{category}_{middle}_{filename}.md" if middle else f"{ext}_{category}_{filename}.md"


def file_hash(filepath):
    try:
        with open(filepath, 'rb') as f:
            return hashlib.md5(f.read(4096)).hexdigest()
    except Exception:
        return ''


# ---- 提取文本 ----

def read_pptx(fp):
    texts = []
    try:
        with zipfile.ZipFile(fp) as z:
            slides = sorted(n for n in z.namelist()
                            if n.startswith('ppt/slides/slide') and n.endswith('.xml'))
            for sp in slides:
                with z.open(sp) as f:
                    tree = ET.parse(f)
                    ns = {'a': 'http://schemas.openxmlformats.org/drawingml/2006/main'}
                    parts = [t.text or '' for t in tree.findall('.//a:t', ns)]
                    joined = ' '.join(parts).strip()
                    if joined:
                        texts.append(joined)
    except Exception as e:
        return f"[PPTX读取失败: {e}]"
    return '\n\n'.join(texts)


def read_pdf(fp):
    try:
        # 云端环境可能没有pandoc，使用替代方法
        import pypdf
        reader = pypdf.PdfReader(fp)
        texts = []
        for page in reader.pages[:10]:  # 只读取前10页
            text = page.extract_text()
            if text:
                texts.append(text)
        return '\n\n'.join(texts) if texts else "[PDF无文本内容]"
    except Exception as e:
        return f"[PDF失败: {e}]"


def read_docx(fp):
    try:
        with zipfile.ZipFile(fp) as z:
            if 'word/document.xml' not in z.namelist():
                return "[非标准docx]"
            with z.open('word/document.xml') as f:
                tree = ET.parse(f)
                ns = {'w': 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'}
                return '\n'.join(t.text or '' for t in tree.findall('.//w:t', ns))
    except Exception as e:
        return f"[DOCX失败: {e}]"


def read_xlsx(fp):
    texts = []
    try:
        with zipfile.ZipFile(fp) as z:
            sheets = sorted(n for n in z.namelist()
                             if n.startswith('xl/worksheets/sheet') and n.endswith('.xml'))
            for sp in sheets[:5]:
                with z.open(sp) as f:
                    tree = ET.parse(f)
                    ns = {'s': 'http://schemas.openxmlformats.org/spreadsheetml/2006/main'}
                    for cell in tree.findall('.//s:c', ns):
                        v = cell.find('s:v', ns)
                        if v is not None and v.text:
                            texts.append(v.text)
    except Exception as e:
        return f"[XLSX失败: {e}]"
    return '\n'.join(texts[:300])


def learn_file(fp, category):
    ext = os.path.splitext(fp)[1].lower()
    if ext == '.pptx': return read_pptx(fp)
    if ext == '.pdf':  return read_pdf(fp)
    if ext == '.docx': return read_docx(fp)
    if ext == '.xlsx': return read_xlsx(fp)
    return "[不支持格式]"


# ---- 优先级分类 ----

HIGH = ['2026年2月','2026年重点工作','MLS','营销方案','工作总结','2026计划',
        '优居集团发','发文汇总','市场占有率','新房市场','GRA','联卖']
MED  = ['述职','月会','培训','投流','优客币','投放验收','城市总','代理商']


def priority(fp):
    if any(k in fp for k in HIGH): return 0
    if any(k in fp for k in MED):  return 1
    return 2


# ---- 主流程 ----

def main():
    print("=" * 55)
    print("业务策略中心 - 增量学习脚本（云端版）")
    print("=" * 55)
    print(f"源目录: {SOURCE_DIR}")
    print(f"输出目录: {OUTPUT_DIR}")
    
    # 创建输出目录
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    
    # 检查源目录
    if not os.path.exists(SOURCE_DIR):
        print(f"\n⚠️ 源目录不存在: {SOURCE_DIR}")
        print("请手动上传文件到该目录，或配置文件同步")
        print("\n建议操作:")
        print("1. 在云端创建目录: mkdir -p /root/.openclaw/workspace/business-strategy-files")
        print("2. 上传业务策略中心文件到该目录")
        print("3. 重新运行本脚本")
        return

    source_files = get_source_files()
    learned_names = get_learned_names()

    # 文件哈希（变更检测）
    cur_hashes = {f: file_hash(f) for f in source_files}
    prev_hashes = {}
    if os.path.exists(MANIFEST):
        for line in open(MANIFEST):
            if '\t' in line:
                p, h = line.strip().split('\t', 1)
                prev_hashes[p] = h

    # 找出新增或变更的文件
    tasks = []
    for sf in source_files:
        ln = to_learn_name(sf)
        changed = (sf not in prev_hashes) or (cur_hashes.get(sf) != prev_hashes.get(sf))
        if ln not in learned_names or changed:
            tasks.append((sf, 'new' if ln not in learned_names else 'changed'))

    tasks.sort(key=lambda x: (priority(x[0]), x[0]))

    new_count = sum(1 for _, t in tasks if t == 'new')
    chg_count = len(tasks) - new_count
    print(f"\n总文件: {len(source_files)} | 已学习无需更新: {len(source_files)-len(tasks)} | 新增: {new_count} | 变更: {chg_count}")

    if not tasks:
        print("✓ 目录无变化，无需学习")
        # 生成空报告
        generate_report([], [])
        return

    print(f"\n开始学习 {len(tasks)} 个文件...\n")

    learned_ok = 0
    failed = []
    high_priority_files = []
    med_priority_files = []
    low_priority_files = []

    for idx, (sf, status) in enumerate(tasks, 1):
        ln = to_learn_name(sf)
        if not ln:
            continue
        
        # 提取分类
        category = sf.replace(SOURCE_DIR + '/', '').split('/')[0] if '/' in sf.replace(SOURCE_DIR + '/', '') else '未分类'
        pri = priority(sf)
        pri_label = ["🔴高", "🟡中", "🟢低"][pri]
        
        print(f"[{idx}/{len(tasks)}] {pri_label} [{status.upper()}] {os.path.basename(sf)}")
        
        try:
            content = learn_file(sf, category)
            out_path = os.path.join(OUTPUT_DIR, ln)
            with open(out_path, 'w', encoding='utf-8') as f:
                f.write(f"# {os.path.basename(sf)}\n\n")
                f.write(f"**分类**: {category}\n\n")
                f.write(f"**优先级**: {pri_label}\n\n")
                f.write(f"**状态**: {'新增' if status == 'new' else '变更'}\n\n")
                f.write("---\n\n")
                f.write(content[:10000])  # 限制长度
            learned_ok += 1
            
            # 记录到优先级列表
            file_info = {"name": os.path.basename(sf), "category": category, "path": sf}
            if pri == 0:
                high_priority_files.append(file_info)
            elif pri == 1:
                med_priority_files.append(file_info)
            else:
                low_priority_files.append(file_info)
                
        except Exception as e:
            print(f"  ✗ 失败: {e}")
            failed.append((sf, str(e)))

    # 更新清单
    with open(MANIFEST, 'w', encoding='utf-8') as mf:
        for f, h in cur_hashes.items():
            mf.write(f"{f}\t{h}\n")

    print(f"\n{'='*55}")
    print(f"学习完成: 成功 {learned_ok}/{len(tasks)}, 失败 {len(failed)}")
    print(f"{'='*55}")

    if failed:
        print("\n失败文件:")
        for f, e in failed[:5]:
            print(f"  - {os.path.basename(f)}: {e}")

    # 生成报告
    generate_report(high_priority_files, med_priority_files, low_priority_files, new_count, chg_count)


def generate_report(high_files, med_files, low_files, new_count=0, chg_count=0):
    """生成学习报告"""
    report_path = os.path.join(OUTPUT_DIR, f"_daily_report_{datetime.datetime.now().strftime('%Y%m%d')}.md")
    
    with open(report_path, 'w', encoding='utf-8') as f:
        f.write("# 📚 业务策略中心每日学习报告\n\n")
        f.write(f"**日期**: {datetime.datetime.now().strftime('%Y年%m月%d日')}\n\n")
        f.write(f"**统计**: 新增 {new_count} 个文件, 变更 {chg_count} 个文件\n\n")
        f.write("---\n\n")
        
        if high_files:
            f.write("## 🔴 高优先级文件\n\n")
            for info in high_files[:10]:
                f.write(f"- **{info['name']}** ({info['category']})\n")
            if len(high_files) > 10:
                f.write(f"- ... 还有 {len(high_files) - 10} 个高优先级文件\n")
            f.write("\n")
        
        if med_files:
            f.write("## 🟡 中优先级文件\n\n")
            for info in med_files[:5]:
                f.write(f"- **{info['name']}** ({info['category']})\n")
            if len(med_files) > 5:
                f.write(f"- ... 还有 {len(med_files) - 5} 个中优先级文件\n")
            f.write("\n")
        
        if low_files:
            f.write(f"## 🟢 低优先级文件 ({len(low_files)} 个)\n\n")
        
        if not high_files and not med_files and not low_files:
            f.write("**今日无新文件需要学习**\n\n")
        
        f.write("---\n\n")
        f.write("*报告由 WorkBuddy 自动生成*\n")
    
    print(f"\n✓ 报告已生成: {report_path}")


if __name__ == "__main__":
    import datetime
    main()