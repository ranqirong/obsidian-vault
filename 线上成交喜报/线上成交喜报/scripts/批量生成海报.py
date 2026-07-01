"""
批量生成成交喜报 v3.0
功能：从 Excel 读取数据，批量生成喜报海报
更新：新增 data_source 数据来源时间（自动填昨天日期）
      支持 Excel 中指定 data_source 列覆盖默认日期
"""

import pandas as pd
import os
import sys
import yaml
import random
import re
from datetime import datetime, timedelta
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont


# ─── 工具函数 ─────────────────────────────────────────────────────────────────

def load_config(config_path):
    with open(config_path, 'r', encoding='utf-8') as f:
        return yaml.safe_load(f)

def hex_to_rgb(hex_color):
    hex_color = hex_color.lstrip('#')
    return tuple(int(hex_color[i:i+2], 16) for i in (0, 2, 4))

def get_text_width(draw, text, font):
    bbox = draw.textbbox((0, 0), text, font=font)
    return bbox[2] - bbox[0]

def draw_text_with_anchor(draw, text, font, color, x, y, anchor="center"):
    text_width = get_text_width(draw, text, font)
    if anchor == "center":
        x = x - text_width // 2
    elif anchor == "right":
        x = x - text_width
    draw.text((x, y), text, font=font, fill=color)

def load_font(font_path, size):
    """加载字体，自动降级"""
    try:
        return ImageFont.truetype(font_path, size)
    except (IOError, OSError):
        bold_path = font_path.replace('Medium', 'Bold').replace('medium', 'Bold')
        try:
            return ImageFont.truetype(bold_path, size)
        except (IOError, OSError):
            print(f"  [WARN] Font not found: {font_path}")
            return ImageFont.load_default()

def resolve_path(raw_path, base_dir):
    """解析相对路径"""
    if not os.path.isabs(raw_path):
        return os.path.normpath(os.path.join(base_dir, raw_path))
    return raw_path


# ─── 单张海报 ─────────────────────────────────────────────────────────────────

def compose_single_poster(config, config_dir, name, store, number,
                           data_source_text, output_dir):
    """合成单张海报并保存，返回输出路径"""

    # 解析底图
    base_images = []
    for p in config['template'].get('base_images', []):
        resolved = resolve_path(p, config_dir)
        if os.path.exists(resolved):
            base_images.append(resolved)

    if not base_images:
        print("  [Error] No valid base images found.")
        return None

    base_image_path = random.choice(base_images)
    base_image = Image.open(base_image_path).convert("RGBA")
    draw = ImageDraw.Draw(base_image)

    # 1. 姓名
    nc = config['content']['name']
    n_font = load_font(resolve_path(nc['font']['path'], config_dir), nc['font']['size'])
    draw_text_with_anchor(draw, name, n_font, hex_to_rgb(nc['font']['color']),
                          nc['position']['x'], nc['position']['y'], nc['position']['anchor'])

    # 2. 门店名
    sc = config['content']['store']
    s_font = load_font(resolve_path(sc['font']['path'], config_dir), sc['font']['size'])
    draw_text_with_anchor(draw, store, s_font, hex_to_rgb(sc['font']['color']),
                          sc['position']['x'], sc['position']['y'], sc['position']['anchor'])

    # 3. 销售数据
    sdc = config['content']['sales_data']
    suffix = sdc.get('suffix', '')
    sales_text = f"{number}{suffix}"
    sd_font = load_font(resolve_path(sdc['font']['path'], config_dir), sdc['font']['size'])
    draw_text_with_anchor(draw, sales_text, sd_font, hex_to_rgb(sdc['font']['color']),
                          sdc['position']['x'], sdc['position']['y'], sdc['position']['anchor'])

    # 4. 数据来源时间（v3.0 新增）
    ds_cfg = config['content'].get('data_source')
    if ds_cfg and data_source_text:
        ds_font = load_font(resolve_path(ds_cfg['font']['path'], config_dir), ds_cfg['font']['size'])
        draw_text_with_anchor(draw, data_source_text, ds_font, hex_to_rgb(ds_cfg['font']['color']),
                              ds_cfg['position']['x'], ds_cfg['position']['y'], ds_cfg['position']['anchor'])

    # 保存
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    safe_name = name.replace('/', '_').replace('\\', '_')
    output_path = os.path.join(output_dir, f"成交喜报_{safe_name}_{timestamp}.png")

    final = Image.new("RGB", base_image.size, (255, 255, 255))
    final.paste(base_image, mask=base_image.split()[-1])
    final.save(output_path, quality=95)

    return output_path


# ─── 主流程 ──────────────────────────────────────────────────────────────────

def main():
    # ── 路径配置 ──────────────────────────────────────────────────────────────
    script_dir  = os.path.dirname(os.path.abspath(__file__))
    config_path = resolve_path("../assets/成交喜报配置模板.yaml", script_dir)

    # Excel 路径：支持命令行传入，否则使用默认路径
    excel_path = sys.argv[1] if len(sys.argv) > 1 else r"E:\线上成交数据.xlsx"

    # 数据日期：支持命令行传入，否则用昨天
    date_str = sys.argv[2] if len(sys.argv) > 2 else \
               (datetime.now() - timedelta(days=1)).strftime("%Y-%m-%d")
    default_ds_text = f"数据来源于U+系统，数据更新{date_str}"

    # ── 加载配置 ──────────────────────────────────────────────────────────────
    config     = load_config(config_path)
    config_dir = os.path.dirname(os.path.abspath(config_path))

    output_dir_raw = config['template']['output_dir']
    output_dir = resolve_path(output_dir_raw, config_dir)
    os.makedirs(output_dir, exist_ok=True)

    # ── 读取 Excel ────────────────────────────────────────────────────────────
    print(f"Reading Excel: {excel_path}")
    try:
        df = pd.read_excel(excel_path, header=1)
    except Exception as e:
        print(f"[Error] Cannot read Excel: {e}")
        return

    print(f"Found {len(df)} rows")
    print(f"Columns: {list(df.columns)}\n")

    # ── 自动识别列名 ──────────────────────────────────────────────────────────
    name_col   = None
    store_col  = None
    number_col = None
    ds_col     = None   # 可选：Excel 中包含自定义数据来源文字的列

    for col in df.columns:
        col_str = str(col)
        if any(k in col_str for k in ['名字', '姓名', 'name']):
            name_col = col
        elif any(k in col_str for k in ['店名', '门店', 'store']):
            store_col = col
        elif any(k in col_str.lower() for k in ['销售', '单', '成交', 'number']):
            number_col = col
        elif any(k in col_str for k in ['数据来源', '来源时间', 'data_source']):
            ds_col = col

    print(f"Detected columns:")
    print(f"  Name       : {name_col}")
    print(f"  Store      : {store_col}")
    print(f"  Number     : {number_col}")
    print(f"  DataSource : {ds_col or '(使用默认: ' + default_ds_text + ')'}\n")

    if not all([name_col, store_col, number_col]):
        print("[Error] Cannot detect required columns (名字/姓名, 店名/门店, 销售/单/成交).")
        print("请检查 Excel 列名是否包含上述关键词。")
        return

    # ── 批量生成 ──────────────────────────────────────────────────────────────
    success_count = 0
    total = len(df)

    for idx, row in df.iterrows():
        name   = str(row[name_col]).strip()   if pd.notna(row[name_col])   else ""
        store  = str(row[store_col]).strip()  if pd.notna(row[store_col])  else ""
        number = str(row[number_col]).strip() if pd.notna(row[number_col]) else ""

        if not name or not number:
            print(f"[Skip] Row {idx+1}: Missing name or number")
            continue

        # 提取数字（如"5单" → "5"）
        num_match = re.search(r'\d+', number)
        if num_match:
            number = num_match.group()

        # 数据来源文字
        if ds_col and pd.notna(row.get(ds_col, None)):
            ds_text = str(row[ds_col]).strip()
        else:
            ds_text = default_ds_text

        print(f"[{idx+1}/{total}] {name} | {store} | {number}单")

        result = compose_single_poster(config, config_dir, name, store, number,
                                       ds_text, output_dir)
        if result:
            print(f"  [OK] {os.path.basename(result)}")
            success_count += 1
        else:
            print(f"  [Fail] Row {idx+1}")

    print(f"\n[Complete] Generated {success_count}/{total} posters")
    print(f"Output: {output_dir}")


if __name__ == "__main__":
    main()
