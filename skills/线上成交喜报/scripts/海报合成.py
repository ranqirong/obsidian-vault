"""
成交喜报合成工具 v3.0
功能：在底图上叠加姓名、门店名、销售数据、数据来源时间
支持：随机选择底图 / 指定底图
更新：新增 data_source 数据来源时间字段
"""

import yaml
import os
import sys
import random
from datetime import datetime, timedelta
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont


def load_config(config_path):
    """加载配置文件"""
    with open(config_path, 'r', encoding='utf-8') as f:
        return yaml.safe_load(f)


def hex_to_rgb(hex_color):
    """十六进制颜色 → RGB 元组"""
    hex_color = hex_color.lstrip('#')
    return tuple(int(hex_color[i:i+2], 16) for i in (0, 2, 4))


def get_text_width(draw, text, font):
    """计算文字像素宽度"""
    bbox = draw.textbbox((0, 0), text, font=font)
    return bbox[2] - bbox[0]


def draw_text_with_anchor(draw, text, font, color, x, y, anchor="center"):
    """
    按锚点绘制文字
    anchor: left / center / right
    """
    text_width = get_text_width(draw, text, font)
    if anchor == "center":
        x = x - text_width // 2
    elif anchor == "right":
        x = x - text_width
    draw.text((x, y), text, font=font, fill=color)


def load_font(font_path, size):
    """加载字体，自动降级回 default 字体"""
    # 解析相对路径（相对于本脚本所在目录）
    if not os.path.isabs(font_path):
        script_dir = os.path.dirname(os.path.abspath(__file__))
        font_path = os.path.normpath(os.path.join(script_dir, font_path))
    try:
        return ImageFont.truetype(font_path, size)
    except (IOError, OSError):
        # Medium 字体可能不存在，降级用 Bold
        bold_path = font_path.replace('Medium', 'Bold').replace('medium', 'Bold')
        try:
            return ImageFont.truetype(bold_path, size)
        except (IOError, OSError):
            print(f"  [WARN] Font not found: {font_path}, using default")
            return ImageFont.load_default()


def compose_poster(config_path, output_name=None,
                   name=None, store=None, number=None, data_source_text=None):
    """
    合成单张海报

    Parameters
    ----------
    config_path     : str  配置文件路径
    output_name     : str  输出文件名（不含扩展名），默认自动生成
    name            : str  覆盖配置中的姓名
    store           : str  覆盖配置中的门店名
    number          : str  覆盖配置中的销售数量
    data_source_text: str  覆盖配置中的数据来源文字
    """
    config = load_config(config_path)

    # ---------- 底图 ----------
    # 解析底图路径（相对于配置文件目录）
    config_dir = os.path.dirname(os.path.abspath(config_path))
    base_images_raw = config['template'].get('base_images', [])
    base_images = []
    for p in base_images_raw:
        if not os.path.isabs(p):
            p = os.path.normpath(os.path.join(config_dir, p))
        if os.path.exists(p):
            base_images.append(p)

    if not base_images:
        print("[Error] No valid base images found.")
        return None

    base_image_path = random.choice(base_images)
    base_image = Image.open(base_image_path).convert("RGBA")
    draw = ImageDraw.Draw(base_image)
    print(f"Base image : {os.path.basename(base_image_path)}")
    print(f"Image size : {base_image.size}")

    # ---------- 解析字体路径辅助（相对于配置文件目录）----------
    def resolve_font_path(raw_path):
        if not os.path.isabs(raw_path):
            return os.path.normpath(os.path.join(config_dir, raw_path))
        return raw_path

    # ---------- 1. 姓名 ----------
    name_cfg = config['content']['name']
    if name:
        name_cfg = dict(name_cfg)
        name_cfg['text'] = name
    n_font = load_font(resolve_font_path(name_cfg['font']['path']), name_cfg['font']['size'])
    n_color = hex_to_rgb(name_cfg['font']['color'])
    draw_text_with_anchor(draw, name_cfg['text'], n_font, n_color,
                          name_cfg['position']['x'], name_cfg['position']['y'],
                          name_cfg['position']['anchor'])
    print(f"[OK] Name    : {name_cfg['text']}")

    # ---------- 2. 门店名 ----------
    store_cfg = config['content']['store']
    if store:
        store_cfg = dict(store_cfg)
        store_cfg['text'] = store
    s_font = load_font(resolve_font_path(store_cfg['font']['path']), store_cfg['font']['size'])
    s_color = hex_to_rgb(store_cfg['font']['color'])
    draw_text_with_anchor(draw, store_cfg['text'], s_font, s_color,
                          store_cfg['position']['x'], store_cfg['position']['y'],
                          store_cfg['position']['anchor'])
    print(f"[OK] Store   : {store_cfg['text']}")

    # ---------- 3. 销售数据 ----------
    sales_cfg = config['content']['sales_data']
    if number:
        sales_cfg = dict(sales_cfg)
        sales_cfg['number'] = str(number)
    prefix = sales_cfg.get('prefix', '')
    num    = sales_cfg.get('number', '')
    suffix = sales_cfg.get('suffix', '')
    sales_text = f"{prefix}{num}{suffix}"
    sd_font = load_font(resolve_font_path(sales_cfg['font']['path']), sales_cfg['font']['size'])
    sd_color = hex_to_rgb(sales_cfg['font']['color'])
    draw_text_with_anchor(draw, sales_text, sd_font, sd_color,
                          sales_cfg['position']['x'], sales_cfg['position']['y'],
                          sales_cfg['position']['anchor'])
    print(f"[OK] Sales   : {sales_text}")

    # ---------- 4. 数据来源时间（新增 v3.0）----------
    ds_cfg = config['content'].get('data_source')
    if ds_cfg:
        ds_cfg = dict(ds_cfg)
        if data_source_text:
            ds_cfg['text'] = data_source_text
        ds_font = load_font(resolve_font_path(ds_cfg['font']['path']), ds_cfg['font']['size'])
        ds_color = hex_to_rgb(ds_cfg['font']['color'])
        draw_text_with_anchor(draw, ds_cfg['text'], ds_font, ds_color,
                              ds_cfg['position']['x'], ds_cfg['position']['y'],
                              ds_cfg['position']['anchor'])
        print(f"[OK] Source  : {ds_cfg['text']}")

    # ---------- 输出 ----------
    output_dir_raw = config['template']['output_dir']
    if not os.path.isabs(output_dir_raw):
        output_dir = os.path.normpath(os.path.join(config_dir, output_dir_raw))
    else:
        output_dir = output_dir_raw
    os.makedirs(output_dir, exist_ok=True)

    if output_name is None:
        safe_name = (name_cfg['text']).replace('/', '_').replace('\\', '_')
        output_name = f"成交喜报_{safe_name}_{datetime.now().strftime('%Y%m%d_%H%M%S')}"

    ext = config['template'].get('output_format', 'png')
    output_path = os.path.join(output_dir, f"{output_name}.{ext}")

    final = Image.new("RGB", base_image.size, (255, 255, 255))
    final.paste(base_image, mask=base_image.split()[-1])
    final.save(output_path, quality=95)

    print(f"\n[SUCCESS] Saved: {output_path}")
    return output_path


if __name__ == "__main__":
    # 默认配置路径（相对于脚本位置）
    script_dir = os.path.dirname(os.path.abspath(__file__))
    config_path = os.path.normpath(os.path.join(script_dir, "../assets/成交喜报配置模板.yaml"))

    # 支持命令行传参：python 海报合成.py 张三 "优居·南宁-大观天下店" 5 "2026-04-16"
    name  = sys.argv[1] if len(sys.argv) > 1 else None
    store = sys.argv[2] if len(sys.argv) > 2 else None
    num   = sys.argv[3] if len(sys.argv) > 3 else None
    date  = sys.argv[4] if len(sys.argv) > 4 else None

    ds_text = f"数据来源于U+系统，数据更新{date}" if date else None

    compose_poster(config_path, name=name, store=store, number=num,
                   data_source_text=ds_text)
