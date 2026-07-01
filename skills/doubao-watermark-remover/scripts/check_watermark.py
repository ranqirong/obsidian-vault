#!/usr/bin/env python3
"""
水印去除效果验证工具

对比原始帧和处理后帧的水印区域，通过像素级亮度分析判断水印是否完全清除。

用法：
  python check_watermark.py <原始帧.png> <处理后帧.png> [--regions x y w h ...]

示例：
  python check_watermark.py original.png cleaned.png
  python check_watermark.py original.png cleaned.png --regions 45 16 370 70 --regions 320 1125 410 145
"""
import sys
import argparse
import numpy as np
from PIL import Image


# Default regions for 豆包AI生成 watermark (720x1280 video)
DEFAULT_REGIONS = [
    (45, 16, 370, 70),      # Top-left
    (320, 1125, 410, 145),   # Bottom-right
]


def parse_args():
    parser = argparse.ArgumentParser(description="水印去除效果验证工具")
    parser.add_argument("original", help="原始帧图片路径")
    parser.add_argument("cleaned", help="处理后帧图片路径")
    parser.add_argument(
        "--regions", nargs=4, type=int, action="append",
        metavar=("X", "Y", "W", "H"),
        help="水印区域 (x y width height)，可多次指定"
    )
    return parser.parse_args()


def analyze_region(img_original, img_cleaned, region, region_name):
    """
    分析单个水印区域的去除效果。

    Args:
        img_original: 原始帧数组 (H, W, C) uint8
        img_cleaned: 处理后帧数组 (H, W, C) uint8
        region: (x, y, w, h) tuple
        region_name: 区域名称（用于显示）

    Returns:
        dict with analysis results
    """
    x, y, w, h = region
    h_img, w_img = img_original.shape[:2]

    # Clamp to image bounds
    x1, x2 = max(0, x), min(w_img, x + w)
    y1, y2 = max(0, y), min(h_img, y + h)

    if x1 >= x2 or y1 >= y2:
        return {"error": "Region out of bounds"}

    orig_roi = img_original[y1:y2, x1:x2]
    clean_roi = img_cleaned[y1:y2, x1:x2]

    # Convert to grayscale
    if len(orig_roi.shape) == 3:
        orig_gray = np.mean(orig_roi, axis=2)
        clean_gray = np.mean(clean_roi, axis=2)
    else:
        orig_gray = orig_roi.astype(float)
        clean_gray = clean_roi.astype(float)

    # Calculate stats
    orig_bright = np.sum(orig_gray > 200) / orig_gray.size * 100
    clean_bright = np.sum(clean_gray > 200) / clean_gray.size * 100
    orig_vbright = np.sum(orig_gray > 230) / orig_gray.size * 100
    clean_vbright = np.sum(clean_gray > 230) / clean_gray.size * 100

    # Pixel difference
    diff = np.abs(orig_roi.astype(float) - clean_roi.astype(float))
    if len(diff.shape) == 3:
        diff = np.mean(diff, axis=2)
    mean_diff = np.mean(diff)
    max_diff = np.max(diff)

    # Verdict
    if clean_bright < 1.0:
        verdict = "✅ 水印已清除"
        verdict_code = "CLEAN"
    elif clean_bright < orig_bright * 0.2:
        verdict = "⚠️ 水印大部分清除，仍有少量残留"
        verdict_code = "MOSTLY_CLEAN"
    else:
        verdict = "❌ 水印残留明显"
        verdict_code = "RESIDUAL"

    return {
        "region_name": region_name,
        "region": (x, y, w, h),
        "orig_bright_pct": orig_bright,
        "clean_bright_pct": clean_bright,
        "orig_vbright_pct": orig_vbright,
        "clean_vbright_pct": clean_vbright,
        "mean_pixel_diff": mean_diff,
        "max_pixel_diff": max_diff,
        "verdict": verdict,
        "verdict_code": verdict_code,
    }


def print_report(results):
    """Print formatted analysis report."""
    print("=" * 70)
    print(" 水印去除效果验证报告")
    print("=" * 70)

    for res in results:
        if "error" in res:
            print(f"\n⚠️  {res.get('region_name', 'Unknown')}: {res['error']}")
            continue

        print(f"\n📍  {res['region_name']}")
        print(f"    坐标: x={res['region'][0]}, y={res['region'][1]}, w={res['region'][2]}, h={res['region'][3]}")
        print(f"    原始帧高亮像素(>200): {res['orig_bright_pct']:.2f}%")
        print(f"    处理后高亮像素(>200): {res['clean_bright_pct']:.2f}%")
        print(f"    原始帧极亮像素(>230): {res['orig_vbright_pct']:.2f}%")
        print(f"    处理后极亮像素(>230): {res['clean_vbright_pct']:.2f}%")
        print(f"    平均像素差异: {res['mean_pixel_diff']:.2f}")
        print(f"    最大像素差异: {res['max_pixel_diff']:.0f}")
        print(f"    {res['verdict']}")

    # Summary
    print("\n" + "=" * 70)
    print(" 总结")
    print("=" * 70)

    clean_count = sum(1 for r in results if r.get("verdict_code") == "CLEAN")
    residual_count = sum(1 for r in results if r.get("verdict_code") == "RESIDUAL")
    partial_count = sum(1 for r in results if r.get("verdict_code") == "MOSTLY_CLEAN")

    print(f"  完全清除: {clean_count}/{len(results)}")
    print(f"  残留明显: {residual_count}/{len(results)}")
    print(f"  部分残留: {partial_count}/{len(results)}")

    if residual_count > 0:
        print("\n❌ 验证未通过：仍有水印残留，建议修正 mask 坐标后重新处理。")
        return False
    elif partial_count > 0:
        print("\n⚠️  验证基本通过：大部分水印已清除，建议检查残留区域。")
        return True
    else:
        print("\n✅ 验证通过：所有水印区域均已清除！")
        return True


def main():
    args = parse_args()

    print(f"原始帧: {args.original}")
    print(f"处理后帧: {args.cleaned}")

    # Load images
    try:
        img_orig = np.array(Image.open(args.original).convert("RGB"))
        img_clean = np.array(Image.open(args.cleaned).convert("RGB"))
    except FileNotFoundError as e:
        print(f"❌ 文件不存在: {e}")
        sys.exit(1)

    if img_orig.shape[:2] != img_clean.shape[:2]:
        print(f"❌ 图片尺寸不一致: 原始{img_orig.shape[:2]}, 处理后{img_clean.shape[:2]}")
        sys.exit(1)

    print(f"图片尺寸: {img_orig.shape[1]}x{img_orig.shape[0]}")

    # Use custom regions or default
    regions = args.regions if args.regions else DEFAULT_REGIONS

    # Analyze each region
    results = []
    region_names = ["左上角水印区", "右下角水印区"] if not args.regions else [f"区域{i+1}" for i in range(len(regions))]

    for (x, y, w, h), name in zip(regions, region_names):
        res = analyze_region(img_orig, img_clean, (x, y, w, h), name)
        results.append(res)

    # Print report
    passed = print_report(results)
    sys.exit(0 if passed else 1)


if __name__ == "__main__":
    main()
