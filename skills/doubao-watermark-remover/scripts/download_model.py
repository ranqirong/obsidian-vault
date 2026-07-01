#!/usr/bin/env python3
"""
LaMa 模型自动下载脚本（带 MD5 校验）

下载地址：
  https://github.com/Sanster/models/releases/download/add_big_lama/big-lama.pt

MD5: e3aa4aaa15225a33ec84f9f4bc47e500
大小: 196MB
"""
import hashlib
import os
import sys
import urllib.request
import urllib.error

MODEL_URL = "https://github.com/Sanster/models/releases/download/add_big_lama/big-lama.pt"
EXPECTED_MD5 = "e3aa4aaa15225a33ec84f9f4bc47e500"
MODEL_DIR = os.path.expanduser("~/.cache/torch/hub/checkpoints")
MODEL_PATH = os.path.join(MODEL_DIR, "big-lama.pt")

# GitHub 镜像（中国网络备用）
MIRRORS = [
    MODEL_URL,
    "https://ghproxy.com/https://github.com/Sanster/models/releases/download/add_big_lama/big-lama.pt",
    "https://mirror.ghproxy.com/https://github.com/Sanster/models/releases/download/add_big_lama/big-lama.pt",
]


def calc_md5(filepath, chunk_size=8192):
    """计算文件 MD5"""
    md5 = hashlib.md5()
    with open(filepath, "rb") as f:
        while chunk := f.read(chunk_size):
            md5.update(chunk)
    return md5.hexdigest()


def download_file(url, dest_path):
    """下载文件，显示进度条"""
    print(f"🔗 下载地址: {url}")
    print(f"💾 保存路径: {dest_path}")

    try:
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req) as response:
            total_size = int(response.headers.get("Content-Length", 0))
            downloaded = 0

            with open(dest_path, "wb") as f:
                while True:
                    chunk = response.read(8192)
                    if not chunk:
                        break
                    f.write(chunk)
                    downloaded += len(chunk)

                    if total_size > 0:
                        pct = downloaded / total_size * 100
                        mb_down = downloaded / 1024 / 1024
                        mb_total = total_size / 1024 / 1024
                        sys.stdout.write(f"\r  ⬇️  {pct:.1f}%  ({mb_down:.1f}/{mb_total:.1f} MB)")
                        sys.stdout.flush()

            print()  # newline
        return True
    except urllib.error.URLError as e:
        print(f"\n❌ 下载失败: {e}")
        return False
    except Exception as e:
        print(f"\n❌ 错误: {e}")
        return False


def verify_model(model_path):
    """校验模型 MD5"""
    print(f"\n🔍 校验 MD5: {model_path}")
    actual_md5 = calc_md5(model_path)
    print(f"   实际 MD5: {actual_md5}")
    print(f"   期望 MD5: {EXPECTED_MD5}")

    if actual_md5 == EXPECTED_MD5:
        print("   ✅ MD5 校验通过！")
        return True
    else:
        print("   ❌ MD5 校验失败！文件可能损坏。")
        return False


def main():
    print("=" * 60)
    print("LaMa 模型下载工具")
    print("=" * 60)

    # 检查模型是否已存在
    if os.path.exists(MODEL_PATH):
        print(f"\n📂 模型已存在: {MODEL_PATH}")
        if verify_model(MODEL_PATH):
            print("✅ 模型完好，无需重新下载。")
            return
        else:
            print("⚠️  模型损坏，重新下载...")
            os.remove(MODEL_PATH)

    # 创建目录
    os.makedirs(MODEL_DIR, exist_ok=True)

    # 尝试从多个镜像下载
    for i, url in enumerate(MIRRORS):
        print(f"\n[{i+1}/{len(MIRRORS)}] 尝试下载...")
        if download_file(url, MODEL_PATH):
            # 校验
            if verify_model(MODEL_PATH):
                print(f"\n🎉 模型下载成功！路径: {MODEL_PATH}")
                print(f"   文件大小: {os.path.getsize(MODEL_PATH) / 1024 / 1024:.1f} MB")
                return
            else:
                print("⚠️  校验失败，尝试下一个镜像...")
                os.remove(MODEL_PATH)

    print("\n❌ 所有镜像均下载失败，请手动下载：")
    print(f"   1. 下载: {MODEL_URL}")
    print(f"   2. 保存到: {MODEL_PATH}")
    print(f"   3. 校验 MD5: {EXPECTED_MD5}")
    sys.exit(1)


if __name__ == "__main__":
    main()
