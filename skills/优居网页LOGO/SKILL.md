---
name: 优居网页LOGO
description: 自动在HTML网页顶部生成优居LOGO浮层。纯LOGO透明显示，无文字标语，无色块背景，叠在页面原有内容之上。默认居中，支持居左、居右。触发词：加LOGO、网页LOGO、添加LOGO、加顶栏、优居header、品牌header、LOGO居中、LOGO居左、加LOGO居左、LOGO居右、加LOGO居右
version: 4.0
author: 卓老师
---

# 优居网页 LOGO 生成器

## 功能描述

在目标 HTML 文件中，自动在页面顶部添加一个**透明 LOGO 浮层**——纯 LOGO 图片显示，无背景色块，无文字标语，叠在页面原有内容之上，不占用布局空间。

## LOGO 位置

支持三种位置，根据用户指令选择：

| 位置 | 触发词 | justify-content | padding |
|------|--------|----------------|---------|
| **居中**（默认） | 加LOGO、LOGO居中、添加LOGO | `center` | `padding-top:18px` |
| **居左** | LOGO居左、加LOGO居左、LOGO靠左 | `flex-start` | `padding:18px 0 0 30px` |
| **居右** | LOGO居右、加LOGO居右、LOGO靠右 | `flex-end` | `padding:18px 30px 0 0` |

- 用户未指定位置时，默认居中
- 用户说"居左"、"靠左"、"左边"时，使用居左布局
- 用户说"居右"、"靠右"、"右边"时，使用居右布局

## 设计规格

- **定位方式**：`position: absolute`（相对于最近的 `position: relative` 祖先容器）
- **背景**：透明，不添加任何色块
- **布局**：flex，默认水平居中（`justify-content: center`）；居左时使用 `justify-content: flex-start`；居右时使用 `justify-content: flex-end`
- **不占空间**：使用绝对定位 + `pointer-events: none`，不影响页面原有内容布局和交互
- **层级**：`z-index: 20`，确保显示在内容上方

### LOGO 图片
- 图片源：本技能包内 `assets/优居.png`（111×35px，RGBA，3081字节）
- 高度：32px，宽度自动等比
- `object-fit: contain; display: block;` 确保 LOGO 完整显示
- 距顶部：18px（`padding-top: 18px`）

## 执行步骤

### Step 1：读取 LOGO 图片并转 base64
- 读取本技能包目录下的 `assets/优居.png` 文件
- 技能包目录路径：`~/.workbuddy/skills/优居网页LOGO/`
- 将图片文件转为 base64 字符串
- Python 示例：
```python
import base64, os
skill_dir = os.path.expanduser("~/.workbuddy/skills/优居网页LOGO")
logo_path = os.path.join(skill_dir, "assets", "优居.png")
with open(logo_path, "rb") as f:
    logo_b64 = base64.b64encode(f.read()).decode("utf-8")
```
- 也可直接从 SKILL.md 底部的 base64 备份复制（当文件不可用时作为 fallback）

### Step 2：读取目标 HTML 文件
- 读取用户指定的 HTML 文件全部内容

### Step 3：找到合适的插入位置
- 找到页面中 `position: relative` 的顶层容器（通常是页面的主容器 `.front`、`.back`、`<main>`、`.cover` 等）
- 如果页面有多个页面/版块（如正反面），在每个版块中分别插入 LOGO 浮层
- 如果找不到 `position: relative` 的容器，则给最近的顶层容器添加 `position: relative`

### Step 4：生成 LOGO 浮层 HTML
根据用户指定的位置，用 Step 1 获取的 base64 字符串替换 `{LOGO的base64}`，生成对应 HTML 代码（所有样式内联，确保兼容性）：

**居中版本（默认）：**
```html
<!-- 优居LOGO 浮层-居中 -->
<div style="position:absolute;top:0;left:0;width:100%;display:flex;justify-content:center;align-items:center;padding-top:18px;z-index:20;pointer-events:none;">
  <img src="data:image/png;base64,{LOGO的base64}" alt="优居" style="height:32px;width:auto;object-fit:contain;display:block;">
</div>
```

**居左版本：**
```html
<!-- 优居LOGO 浮层-居左 -->
<div style="position:absolute;top:0;left:0;width:100%;display:flex;justify-content:flex-start;align-items:center;padding:18px 0 0 30px;z-index:20;pointer-events:none;">
  <img src="data:image/png;base64,{LOGO的base64}" alt="优居" style="height:32px;width:auto;object-fit:contain;display:block;">
</div>
```

**居右版本：**
```html
<!-- 优居LOGO 浮层-居右 -->
<div style="position:absolute;top:0;left:0;width:100%;display:flex;justify-content:flex-end;align-items:center;padding:18px 30px 0 0;z-index:20;pointer-events:none;">
  <img src="data:image/png;base64,{LOGO的base64}" alt="优居" style="height:32px;width:auto;object-fit:contain;display:block;">
</div>
```

### Step 5：插入到 HTML 中
- 在每个 `position: relative` 的页面容器内部、第一个子元素之前插入 LOGO 浮层
- 由于使用绝对定位，不改变任何现有布局

### Step 6：输出结果
- 保存修改后的 HTML 文件
- 生成预览供用户确认

## 注意事项

1. LOGO 图片优先从技能包内 `assets/优居.png` 读取并转 base64 内嵌，不依赖外部文件路径
2. 如果技能包内图片文件不可用，可使用下方 base64 备份作为 fallback
3. **不添加任何背景色块**——LOGO 直接浮在页面原有底图上，透明显示
4. **不添加任何文字标语**——只放 LOGO 图片，无中英文标语
5. `pointer-events: none` 确保浮层不遮挡页面交互
6. LOGO 默认居中显示；用户指定居左时使用 `justify-content: flex-start` + `padding:18px 0 0 30px`；用户指定居右时使用 `justify-content: flex-end` + `padding:18px 30px 0 0`
7. 如果页面容器没有 `position: relative`，需要先添加该属性才能让绝对定位生效

## LOGO 资源

- **文件路径**：`assets/优居.png`（技能包内）
- **尺寸**：111×35px
- **格式**：RGBA PNG
- **文件大小**：3081 字节
- **base64 备份**（当 assets 文件不可用时使用）：

```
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
```

## 更新日志

- **v4.0**（2026-04-25）：架构升级——LOGO图片（assets/优居.png）打包进技能包内，运行时从包内读取图片转base64，不再依赖外部文件路径；base64作为fallback备份保留在SKILL.md中
- **v3.2**（2026-04-25）：新增LOGO居左选项，触发词"LOGO居左/加LOGO居左/LOGO靠左"；居左使用flex-start+左侧padding
- **v3.1**（2026-04-25）：新增LOGO居右选项，触发词"LOGO居右/加LOGO居右/LOGO靠右"；居右使用flex-end+右侧padding
- **v3.0**（2026-04-25）：全面改版——去除文字标语，只保留LOGO；去除色块背景，改为透明浮层；LOGO居中显示；使用absolute定位不占布局空间；LOGO更新为111×35px高清版
- **v2.0**（2026-04-25）：LOGO更新为114×36px版本；优化CSS防止LOGO被截断
- **v1.0**（2026-04-25）：初始版本
