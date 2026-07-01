# 豆包 AI 水印无痕去除 Skill（LaMa 版）

使用 **LaMa AI Inpainting** 深度学习模型，对带有"豆包AI生成"水印的视频/图片进行**无痕去除**。

> ✅ 已验证：水印区域高亮像素降至 0.00%，视觉完全干净，无残留。

---

## 效果对比

| 方案 | 效果 | 速度 | 推荐 |
|------|------|------|------|
| 亮度检测（v1-v5） | ❌ 半透明水印无法识别 | 快 | 不推荐 |
| OpenCV Inpainting | ⚠️ 痕迹明显 | 快 | 不推荐 |
| ffmpeg delogo | ⚠️ 区域模糊 | 极快 | 不推荐 |
| **LaMa AI（本Skill）** | **✅ 无痕** | 慢（~0.3fps） | **★推荐** |

---

## 快速开始

### 1. 安装依赖

```bash
cd doubao-watermark-remover/scripts
pip install -r requirements.txt
# 另需系统安装 ffmpeg：macOS: brew install ffmpeg，Ubuntu: apt install ffmpeg
```

### 2. 下载 LaMa 模型（首次使用）

```bash
cd doubao-watermark-remover/scripts
python download_model.py
```

脚本会自动下载 `big-lama.pt`（196MB）并校验 MD5。

### 3. 去除视频水印

```bash
python remove_watermark_lama_pytorch.py input.mp4 -o output_clean.mp4
```

---

## 详细文档

请参阅 `SKILL.md` 获取完整使用指南，包括：

- 环境依赖详解
- 模型下载（自动/手动）
- 自定义水印位置
- 设备选择（CPU / Apple Silicon GPU）
- 豆包水印坐标参考
- 技术原理（为什么 LaMa 能做到无痕）
- 常见问题解答

---

## 文件结构

```
doubao-watermark-remover/
├── SKILL.md                            # 完整使用文档
├── README.md                           # 本文件
├── assets/
│   └── doubao_alpha.png              # 旧版资源（已废弃）
├── references/
│   └── algorithm.md                  # 旧版算法说明（已废弃）
└── scripts/
    ├── remove_watermark_lama_pytorch.py  # ★ 主脚本
    ├── download_model.py                  # 模型下载（MD5 校验）
    ├── measure_watermark.py              # 水印坐标测量工具
    ├── check_watermark.py                # 去水印效果验证工具
    ├── requirements.txt                   # Python 依赖
    └── legacy/                          # 旧版脚本（弃用）
```

---

## 豆包水印坐标（默认）

| 位置 | 坐标（X Y 宽度 高度） | 适用分辨率 |
|------|------------------------|-----------|
| 左上角 | `45 16 370 70` | 720×1280 |
| 右下角 | `320 1125 410 145` | 720×1280 |

如果视频分辨率不同，使用 `measure_watermark.py` 重新测量。

---

## 技术原理

LaMa（Large Mask Inpainting）是深度学习修复模型：

1. **输入**：带 mask 的原图（mask 标记需要修复的区域）
2. **推理**：模型理解图像语义，生成自然的修复内容
3. **输出**：修复后的图像，与水印区域周围背景自然融合

**处理流水线**：
```
输入视频 → ffmpeg 提取帧 → 逐帧 LaMa 修复 → ffmpeg 重新合成（保留音频） → 输出视频
```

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
