---
name: doubao-watermark-remover
description: 使用 LaMa AI Inpainting 无痕去除豆包 AI 视频/图片水印（"豆包AI生成"）。支持视频逐帧处理并保留音频，本地 PyTorch 推理，无需联网。触发词：去除水印、去水印、豆包水印、去除豆包AI生成、视频去水印。
---

# 豆包 AI 水印无痕去除 Skill（LaMa 版）

使用 **LaMa AI Inpainting** 深度学习模型，对带有"豆包AI生成"水印的视频/图片进行**无痕去除**，效果远超传统亮度检测或 OpenCV Inpainting 方案。

> ✅ 已验证：对 720×1280 视频逐帧处理，水印区域高亮像素(>200)降至 0.00%，视觉完全干净。

---

## 效果对比

| 方案 | 效果 | 速度 | 推荐 |
|------|------|------|------|
| 亮度检测（v1-v5） | ❌ 半透明水印无法识别 | 快 | 不推荐 |
| OpenCV Inpainting | ⚠️ 痕迹明显 | 快 | 不推荐 |
| ffmpeg delogo | ⚠️ 区域模糊 | 极快 | 不推荐 |
| **LaMa AI（本Skill）** | **✅ 无痕** | 慢（~0.3fps） | **★推荐** |

---

## 环境依赖

### 必需
- Python 3.9+
- ffmpeg（视频提取/合成，需系统安装）
- PyTorch（CPU 版即可）

### Python 依赖
```
torch>=2.0.0
numpy>=1.24.0
Pillow>=10.0.0
opencv-python-headless>=4.8.0
```

### 安装依赖
```bash
cd /path/to/doubao-watermark-remover/scripts
pip install -r requirements.txt
```

> **注意**：ffmpeg 需单独安装，macOS: `brew install ffmpeg`，Ubuntu: `apt install ffmpeg`

---

## 首次使用：下载 LaMa 模型

本 Skill 使用 **LaMa PyTorch JIT 模型**（`big-lama.pt`，196MB），需提前下载。

### 自动下载（推荐）
```bash
cd /path/to/doubao-watermark-remover/scripts
python download_model.py
```

脚本会自动：
1. 从 GitHub Releases 下载 `big-lama.pt`
2. 校验 MD5（`e3aa4aaa15225a33ec84f9f4bc47e500`）
3. 保存到 `~/.cache/torch/hub/checkpoints/big-lama.pt`

### 手动下载
```bash
mkdir -p ~/.cache/torch/hub/checkpoints
curl -L -o ~/.cache/torch/hub/checkpoints/big-lama.pt \
  "https://github.com/Sanster/models/releases/download/add_big_lama/big-lama.pt"

# 校验 MD5
md5 ~/.cache/torch/hub/checkpoints/big-lama.pt
# 正确值：e3aa4aaa15225a33ec84f9f4bc47e500
```

> ⚠️ 中国网络环境 GitHub Releases 可能下载缓慢，脚本内置了重试逻辑。

---

## 使用方法

### 视频去水印（主要用途）

```bash
cd /path/to/doubao-watermark-remover/scripts

# 使用默认水印坐标（豆包AI生成，720×1280 视频）
python remove_watermark_lama_pytorch.py <输入视频> -o <输出视频>

# 示例
python remove_watermark_lama_pytorch.py /Users/xxx/Downloads/input.mp4 -o output_clean.mp4
```

### 自定义水印位置

如果视频分辨率不是 720×1280，需手动指定水印区域坐标：

```bash
python remove_watermark_lama_pytorch.py input.mp4 -o output.mp4 \
  --regions 45 16 370 70 \
  --regions 320 1125 410 145
```

参数格式：`--regions X Y 宽度 高度`（可多次指定）

### 设备选择

```bash
# CPU（默认，兼容性好）
python remove_watermark_lama_pytorch.py input.mp4 -o output.mp4 --device cpu

# Apple Silicon GPU（MPS，速度更快）
python remove_watermark_lama_pytorch.py input.mp4 -o output.mp4 --device mps
```

---

## 豆包水印坐标参考

"豆包AI生成"水印在视频中**固定出现在两个位置**：

| 位置 | 坐标（X Y 宽度 高度） | 适用分辨率 |
|------|------------------------|-----------|
| 左上角 | `45 16 370 70` | 720×1280 |
| 右下角 | `320 1125 410 145` | 720×1280 |

### 坐标测量方法

如果视频分辨率不同，可通过以下 Python 代码精确测量水印实际像素范围：

```python
import numpy as np
from PIL import Image

img = np.array(Image.open("frame.png"))
# 提取水印区域，计算非背景像素范围
# 详见 scripts/measure_watermark.py（待创建）
```

---

## 技术原理

### 为什么 LaMa 能做到无痕去除？

传统方法（亮度检测、OpenCV Inpainting）的局限：
- **亮度检测**：豆包水印是"保持背景色调、仅增加亮度"的半透明叠加，阈值法无法可靠识别
- **OpenCV Inpainting**：基于图像修复算法，宽区域修复痕迹明显

**LaMa（Large Mask Inpainting）** 是深度学习修复模型：
- 输入：带 mask 的原图 → 输出：修复后的图像
- 训练数据：大量"带缺失区域的图像→完整图像"对
- 优势：**理解图像语义**，修复区域与周围背景自然融合

### 处理流水线

```
输入视频
  ↓ ffmpeg 提取帧
帧序列（PNG）
  ↓ 逐帧 LaMa Inpainting
修复后帧序列
  ↓ ffmpeg 重新合成（保留音频）
输出视频（MP4）
```

### 关键代码逻辑

```python
# 1. 创建水印 mask
mask = np.zeros((h, w), dtype=np.uint8)
mask[y1:y2, x1:x2] = 255  # 255 = 需要修复的区域

# 2. 图像 padding 到 8 的倍数（LaMa 要求）
pad_image = pad_img_to_modulo(image_rgb, mod=8)
pad_mask = pad_img_to_modulo(mask, mod=8)

# 3. 归一化 + 推理
image_tensor = norm_img(pad_image)  # [C,H,W], float32 [0,1]
mask_tensor = (norm_img(pad_mask) > 0) * 1
output = model(image_tensor, mask_tensor)

# 4. 后处理：裁剪回原始尺寸
result = output[0].permute(1,2,0).cpu().numpy()
result = np.clip(result * 255, 0, 255).astype(np.uint8)[:h, :w, :]
```

---

## 文件结构

```
doubao-watermark-remover/
├── SKILL.md                          # 本文件
├── README.md                         # 项目说明（GitHub 展示用）
├── assets/                           # 资源文件
│   └── doubao_alpha.png             # 旧版 Alpha 贴图（已废弃）
├── references/                       # 参考文档
│   └── algorithm.md                 # 旧版算法说明
└── scripts/
    ├── remove_watermark_lama_pytorch.py  # ★ 主脚本（LaMa PyTorch 版）
    ├── download_model.py                  # 模型下载脚本（带 MD5 校验）
    ├── requirements.txt                   # Python 依赖
    ├── measure_watermark.py              # 水印坐标测量工具（可选）
    └── legacy/                          # 旧版脚本（已废弃，保留参考）
        ├── remove_watermark.py           # v1 亮度检测版
        ├── remove_watermark_v2.py       # v2 动态检测版
        ├── remove_watermark_v3.py       # v3 2D异常检测版
        ├── remove_watermark_v4.py       # v4 形态过滤版
        ├── remove_watermark_v5.py       # v5 全numpy向量化版
        ├── remove_watermark_opencv.py    # OpenCV Inpainting 版
        ├── remove_watermark_lama_onnx.py # LaMa ONNX 版（输出全白，不可用）
        └── capture_alpha_map.py         # Alpha 贴图捕获工具（旧版）
```

---

## 常见问题

### Q1：处理速度很慢怎么办？

LaMa 模型推理较慢（~0.3fps on CPU）。加速方案：
1. 使用 `--device mps`（Apple Silicon GPU 加速）
2. 降低视频分辨率后处理（ffmpeg 缩放）
3. 只处理水印所在的关键帧区域（脚本暂不支持，需手动裁剪视频）

### Q2：输出视频没有音频？

脚本会尝试保留原始音频（`ffmpeg -map 1:a?`）。如果原始视频无音频轨，输出自然也无音频。

### Q3：如何验证水印是否完全清除？

使用像素级亮度检测脚本：
```bash
python check_watermark.py <原始帧.png> <处理后帧.png>
```

### Q4：模型下载失败（中国网络问题）？

手动下载后放到 `~/.cache/torch/hub/checkpoints/big-lama.pt`，或使用镜像：
```bash
# 使用 ghproxy 镜像
export GH_PROXY=https://ghproxy.com/
python download_model.py
```

### Q5：水印位置和我的视频不一样？

使用截图工具截取视频帧，用图像编辑器（如 Preview）测量水印像素坐标，然后通过 `--regions` 参数传入。

---

## 更新日志

### v2.0（2026-06-11）— LaMa 重构版
- ✅ 使用 LaMa PyTorch JIT 模型，效果无痕
- ✅ 支持视频逐帧处理，保留音频
- ✅ 自动下载模型（带 MD5 校验）
- ✅ 修正水印坐标（V1 版坐标太小导致残留）
- ❌ 废弃所有 v1-v5 亮度检测脚本
- ❌ 废弃 OpenCV Inpainting 方案

### v1.0（2026-06-10）— 初始版本
- 亮度异常检测 + Alpha 贴图方法
- 仅支持图片，效果有限

---

## 许可证

MIT License

## 作者

- 原始算法：Sanster（LaMa 模型）
- Skill 封装：zhengsuanfa
- 豆包水印坐标测量：ranqirong

## 相关链接

- [LaMa 论文](https://arxiv.org/abs/2104.00675)
- [Sanster/models - LaMa 模型下载](https://github.com/Sanster/models/releases/tag/add_big_lama)
- [iopaint - LaMa 推理实现](https://github.com/Sanster/iopaint)
