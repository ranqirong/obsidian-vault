---
name: U+线上成交海报模版
description: 可根据提供的数据批量生成成交喜报, or mentions "生成线上成交喜报", "成交喜报", "生成喜报". Supports single poster generation with custom data or batch generation from Excel files. Includes 3 base templates and HONORSansCN fonts.
version: "3.0"
updated: "2026-04-17"
---

# 线上成交喜报 Skills

为优居南宁生成线上成交喜报海报。支持单张生成（手动输入数据）和批量生成（从 Excel 读取），自动叠加姓名、门店名、销售数量、数据来源时间到底图上。

## 触发词

用户说以下任意内容时触发本 Skill：
- 生成线上成交喜报 / 成交喜报 / 生成喜报
- 批量生成喜报 / 从 Excel 生成喜报
- 帮我出喜报 / 做一张喜报
- 成交海报 / 喜报海报

---

## 技能包内容（开箱即用）

| 文件 | 说明 |
|------|------|
| `assets/base_images/模版01-03.png` | 3 张底图模版（2000×4333px） |
| `assets/fonts/HONORSansCN-Heavy.ttf` | 字体：姓名、销售数字 |
| `assets/fonts/HONORSansCN-Bold.ttf` | 字体：门店名、数据来源 |
| `assets/成交喜报配置模板.yaml` | 完整配置文件（含 data_source 字段） |
| `scripts/海报合成.py` | 单张海报生成脚本 v3.0 |
| `scripts/批量生成海报.py` | 批量生成脚本 v3.0 |

---

## 配置文件说明（v3.0 新增 data_source）

配置文件路径：`assets/成交喜报配置模板.yaml`

```yaml
content:
  name:           # 姓名：font size=170, y=2300
  store:          # 门店名：font size=75, y=2600
  sales_data:     # 销售数量（数字+单）：font size=300, y=3200
  data_source:    # ★ 新增！数据来源时间：font size=60, y=4120
    text: "数据来源于U+系统，数据更新2026-01-01"
```

**data_source 字段规则：**
- 单张生成：AI 自动根据用户输入的日期或默认昨天日期填写
- 批量生成：自动用昨天日期；若 Excel 中有"数据来源"列则以该列为准

---

## 工作流程

### 场景一：单张生成

**用户输入示例：**
> 生成线上成交喜报：张三 / 优居·南宁-优居优住大观天下1店 / 成交5单

**执行步骤：**
1. 解析用户输入，提取：name、store、number
2. 确认或推断日期（默认昨天）
3. 构建 data_source_text：`"数据来源于U+系统，数据更新{date}"`
4. 更新配置文件中对应字段
5. 调用 `scripts/海报合成.py`
6. 返回生成路径，交付给用户

**代码调用方式：**
```python
from 海报合成 import compose_poster
import os

script_dir  = os.path.dirname(os.path.abspath(__file__))
config_path = os.path.join(script_dir, "../assets/成交喜报配置模板.yaml")

output = compose_poster(
    config_path,
    name  = "张三",
    store = "优居·南宁-优居优住大观天下1店",
    number = "5",
    data_source_text = "数据来源于U+系统，数据更新2026-04-16"
)
print(f"已生成：{output}")
```

---

### 场景二：批量生成（Excel）

**用户输入示例：**
> 从 E:\线上成交数据.xlsx 批量生成线上成交喜报

**Excel 格式要求：**
- 第 1 行：可以是标题行
- 第 2 行：**列名行**（脚本用 `header=1` 读取）
- 第 3 行起：数据

| 姓名 | 门店 | 成交数 |
|------|------|--------|
| 张三 | 优居·南宁-优居优住大观天下1店 | 1单 |
| 李四 | 优居·南宁-优居优住凤岭店 | 3单 |

**列名关键词（自动识别）：**
- 姓名列：名字 / 姓名 / name
- 门店列：店名 / 门店 / store
- 数量列：销售 / 单 / 成交 / number
- 来源列（可选）：数据来源 / 来源时间 / data_source

**命令行执行：**
```bash
python scripts/批量生成海报.py "E:\线上成交数据.xlsx" "2026-04-16"
# 参数1：Excel路径（可省略，默认 E:\线上成交数据.xlsx）
# 参数2：数据日期（可省略，默认昨天）
```

---

### 场景三：调整文字位置 / 字体大小

当用户说「姓名太低了」「数字太小了」「门店名偏右」时：

1. 读取当前配置文件
2. 按需调整参数：
   - 文字偏上/下：修改 `position.y`（减小=上移，增大=下移）
   - 文字偏左/右：修改 `position.x`
   - 字体太小/大：修改 `font.size`
3. 更新配置文件
4. 重新生成并展示效果

**各字段默认坐标（底图 2000×4333px）：**

| 字段 | x | y | anchor | font_size |
|------|---|---|--------|-----------|
| 姓名 | 1000 | 2300 | center | 170 |
| 门店名 | 1000 | 2600 | center | 75 |
| 销售数字 | 1000 | 3200 | center | 300 |
| 数据来源 | 1000 | 4120 | center | 60 |

---

## 运行前置要求

```bash
pip install Pillow PyYAML pandas openpyxl
```

---

## 常见问题

| 问题 | 解决方案 |
|------|----------|
| 文字不显示 | 检查字体颜色与底图是否接近，改用对比色 |
| 字体加载失败（Medium） | 脚本自动降级为 Bold，无需手动处理 |
| Excel 列名识别失败 | 确保列名包含：名字/姓名、店名/门店、销售/单 |
| 路径报错 | 使用绝对路径或相对于配置文件的路径 |
| 底图不存在 | 检查 `assets/base_images/` 目录是否有模版文件 |

---

## 注意事项

- ✅ 所有资源已内置（底图 + 字体），无需额外准备
- ✅ data_source 字段为 v3.0 新增，旧配置文件不含此字段时脚本自动跳过
- ✅ 底图从 3 张模版中**随机选择**，每次生成风格不同
- ✅ 输出文件自动命名：`成交喜报_姓名_时间戳.png`
- ✅ 输出目录自动创建，无需手动创建
