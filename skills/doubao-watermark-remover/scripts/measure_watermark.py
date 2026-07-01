#!/usr/bin/env python3
"""
豆包水印坐标精确测量工具

用法：
  python measure_watermark.py <视频帧图片.png>

功能：
  1. 自动检测"豆包AI生成"水印的像素范围
  2. 输出精确的 (x, y, width, height) 坐标
  3. 支持左上角和右下角两个水印位置

原理：
  豆包水印是半透明白色文字叠加。
  通过亮度阈值（>160）检测非背景像素，然后计算边界框。
"""
import sys
import numpy as np
from PIL import Image


def measure_watermark(image_path, threshold=160):
    """
    测量图片中水印的精确像素范围。

    Args:
        image_path: 图片路径（建议用 ffmpeg 截取视频帧）
        threshold: 亮度阈值，高于此值的像素认为是水印（默认160）

    Returns:
        List of (x, y, w, h) tuples for each detected watermark region
    """
    img = np.array(Image.open(image_path).convert("RGB"))
    h, w = img.shape[:2]

    print(f"图片尺寸: {w}x{h}")
    print(f"亮度阈值: {threshold}")
    print("=" * 60)

    # Convert to grayscale
    gray = np.mean(img, axis=2)

    # Find watermark pixels (bright pixels)
    watermark_mask = gray > threshold
    watermark_pixels = np.sum(watermark_mask)
    watermark_pct = watermark_pixels / (h * w) * 100

    print(f"高亮像素(>{threshold}): {watermark_pixels} ({watermark_pct:.2f}%)")

    if watermark_pixels == 0:
        print("❌ 未检测到水印像素，请降低阈值或检查图片。")
        return []

    # Find connected components (group nearby watermark pixels)
    # Simple approach: find rows and columns with watermark pixels
    rows_with_watermark = np.any(watermark_mask, axis=1)
    cols_with_watermark = np.any(watermark_mask, axis=0)

    # Split into separate regions (top-left and bottom-right)
    # Heuristic: top region is in top 20% of image, bottom region is in bottom 20%
    top_boundary = h // 5
    bottom_boundary = 4 * h // 5

    regions = []

    # Top-left region (typically in top-left area)
    top_rows = np.where(rows_with_watermark & (np.arange(h) < top_boundary))[0]
    top_cols = np.where(cols_with_watermark & (np.arange(w) < w // 2))[0]

    if len(top_rows) > 0 and len(top_cols) > 0:
        y1, y2 = top_rows[0], top_rows[-1]
        x1, x2 = top_cols[0], top_cols[-1]
        # Add margin
        margin = 5
        y1 = max(0, y1 - margin)
        y2 = min(h, y2 + margin)
        x1 = max(0, x1 - margin)
        x2 = min(w, x2 + margin)
        regions.append((x1, y1, x2 - x1, y2 - y1))
        print(f"\n🔍 检测到左上角水印区域:")
        print(f"   Y范围: {y1} ~ {y2} (高度: {y2 - y1})")
        print(f"   X范围: {x1} ~ {x2} (宽度: {x2 - x1})")
        print(f"   建议坐标: --regions {x1} {y1} {x2 - x1} {y2 - y1}")

    # Bottom-right region (typically in bottom-right area)
    botom_rows = np.where(rows_with_watermark & (np.arange(h) > bottom_boundary))[0]
    botom_cols = np.where(cols_with_watermark & (np.arange(w) > w // 2))[0]

    if len(botom_rows) > 0 and len(botom_cols) > 0:
        y1, y2 = botom_rows[0], botom_rows[-1]
        x1, x2 = botom_cols[0], botom_cols[-1]
        # Add margin
        margin = 5
        y1 = max(0, y1 - margin)
        y2 = min(h, y2 + margin)
        x1 = max(0, x1 - margin)
        x2 = min(w, x2 + margin)
        regions.append((x1, y1, x2 - x1, y2 - y1))
        print(f"\n🔍 检测到右下角水印区域:")
        print(f"   Y范围: {y1} ~ {y2} (高度: {y2 - y1})")
        print(f"   X范围: {x1} ~ {x2} (宽度: {x2 - x1})")
        print(f"   建议坐标: --regions {x1} {y1} {x2 - x1} {y2 - y1}")

    if len(regions) == 0:
        print("\n⚠️  未检测到明显的水印区域，尝试降低阈值...")
        if threshold > 100:
            return measure_watermark(image_path, threshold=100)

    return regions


def extract_frame(video_path, timestamp=5, output_path=None):
    """
    从视频中提取指定时间戳的帧（依赖 ffmpeg）。

    Args:
        video_path: 视频文件路径
        timestamp: 时间戳（秒）
        output_path: 输出图片路径（默认自动生成）

    Returns:
        output_path or None if failed
    """
    import subprocess

    if output_path is None:
        base = video_path.rsplit(".", 1)[0]
        output_path = f"{base}_frame_{timestamp}s.png"

    cmd = [
        "ffmpeg", "-y",
        "-ss", str(timestamp),
        "-i", video_path,
        "-vframes", "1",
        output_path
    ]

    try:
        subprocess.run(cmd, capture_output=True, check=True)
        print(f"✅ 帧已提取: {output_path}")
        return output_path
    except subprocess.CalledProcessError as e:
        print(f"❌ 帧提取失败: {e}")
        return None
    except FileNotFoundError:
        print("❌ ffmpeg 未安装，请手动用图像编辑器截取视频帧。")
        return None


def main():
    if len(sys.argv) < 2:
        print("用法:")
        print("  python measure_watermark.py <图片路径>")
        print("  python measure_watermark.py --video <视频路径> [--time 5]")
        print()
        print("示例:")
        print("  python measure_watermark.py frame.png")
        print("  python measure_watermark.py --video input.mp4 --time 5")
        sys.exit(1)

    if sys.argv[1] == "--video":
        # Extract frame from video first
        video_path = sys.argv[2]
        timestamp = 5
        if "--time" in sys.argv:
            idx = sys.argv.index("--time")
            timestamp = int(sys.argv[idx + 1])

        print(f"从视频提取第 {timestamp} 秒帧...")
        frame_path = extract_frame(video_path, timestamp)
        if frame_path is None:
            sys.exit(1)
    else:
        frame_path = sys.argv[1]

    # Measure watermark
    regions = measure_watermark(frame_path)

    if len(regions) > 0:
        print("\n" + "=" * 60)
        print("📋 完整命令示例:")
        print("=" * 60)
        cmd = "python remove_watermark_lama_pytorch.py input.mp4 -o output.mp4"
        for x, y, w, h in regions:
            cmd += f" --regions {x} {y} {w} {h}"
        print(cmd)
        print()


if __name__ == "__main__":
    main()
