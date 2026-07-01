#!/usr/bin/env python3
"""
业务策略中心目录增量学习脚本
- 只学习新增或变更的文件
- 高/中/低优先级分类学习
- 输出学习摘要供通知使用
"""
import os
import sys
import subprocess
import hashlib
import zipfile
from xml.etree import ElementTree as ET

SOURCE_DIR = "/Users/ranqirong/Library/Containers/com.tencent.WeWorkMac/Data/WeDrive/优居集团/业务策略中心"
OUTPUT_DIR = "/Users/ranqirong/WorkBuddy/Claw/.learning_output"
MANIFEST    = os.path.join(OUTPUT_DIR, "_learned_manifest.txt")

EXTENSIONS = ['.pptx', '.pdf', '.docx', '.xlsx']


def get_source_files():
    result = subprocess.run(
        f"find '{SOURCE_DIR}' -type f \\( -name '*.pptx' -o -name '*.pdf' -o -name '*.docx' -o -name '*.xlsx' \\)",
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
        r = subprocess.run(['pandoc', fp, '-t', 'plain', '--wrap=none'],
                           capture_output=True, text=True, timeout=60)
        return r.stdout if r.returncode == 0 else f"[PDF失败: {r.stderr[:100]}]"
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
    print("业务策略中心 - 增量学习脚本")
    print("=" * 55)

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
    print(f"总文件: {len(source_files)} | 已学习无需更新: {len(source_files)-len(tasks)} | 新增: {new_count} | 变更: {chg_count}")

    if not tasks:
        print("✓ 目录无变化，无需学习")
        return

    print(f"\n开始学习 {len(tasks)} 个文件...\n")

    learned_ok = 0
    failed = []
    summaries = []

    for sf, ct in tasks:
        ln = to_learn_name(sf)
        rel = sf.replace(SOURCE_DIR + '/', '')
        tag = '[新]' if ct == 'new' else '[变]'
        prio_label = ['⭐⭐⭐', '⭐⭐', '⭐'][priority(sf)]
        print(f"  {prio_label} {tag} {rel}")

        try:
            content = learn_file(sf, rel.split('/')[0])
            out_path = os.path.join(OUTPUT_DIR, ln)
            with open(out_path, 'w', encoding='utf-8') as out:
                out.write(f"# {rel}\n\n{content}")
            learned_ok += 1
            summaries.append(f"✅ {rel}")
            print(f"    ✓ -> {ln}")
        except Exception as e:
            failed.append((rel, str(e)))
            summaries.append(f"❌ {rel}: {str(e)[:40]}")
            print(f"    ✗ 失败: {e}")

    # 更新manifest
    with open(MANIFEST, 'w') as mf:
        for sf in source_files:
            mf.write(f"{sf}\t{cur_hashes.get(sf,'')}\n")

    print(f"\n{'='*55}")
    print(f"完成: {learned_ok} 成功, {len(failed)} 失败")
    print(f"{'='*55}")
    print("\n=== 学习摘要 ===")
    for s in summaries:
        print(f"  {s}")

    # 输出JSON供自动化脚本读取
    import json
    report_path = os.path.join(OUTPUT_DIR, "_last_learn_report.json")
    new_files     = [sf for sf, t in tasks if t == 'new']
    changed_files = [sf for sf, t in tasks if t == 'changed']
    with open(report_path, 'w', encoding='utf-8') as rp:
        json.dump({
            'ok': learned_ok, 'failed': len(failed), 'total': len(tasks),
            'new_files': new_files, 'changed_files': changed_files,
            'summaries': summaries, 'failed_detail': failed
        }, rp, ensure_ascii=False)
    print(f"\n报告已保存: {report_path}")

    # 企微消息推送
    if learned_ok > 0:
        try:
            notify_script = os.path.join(os.path.dirname(__file__), 'wecom_notify.py')
            result = subprocess.run(
                [sys.executable, notify_script],
                capture_output=True, text=True, timeout=30
            )
            if result.returncode == 0:
                print("✅ 企微通知已发送")
            else:
                print(f"⚠️  企微通知失败: {result.stderr[:100]}")
        except Exception as e:
            print(f"⚠️  企微通知异常: {e}")
    else:
        print("ℹ️  无新内容，跳过企微通知")


if __name__ == '__main__':
    main()
