# SOP：数据指标报表导出

## 🎯 触发条件
用户提到：指标、报表、城市数据、统计指标、交易指标、签单指标、IM指标、绑定指标、房源指标、C端指标、用户行为指标、流量指标、活跃指标、商机指标、带看指标、成交指标等。

## 🎬 场景开场白

数据指标报表是所有场景里**最复杂**的一个——因为它要回答 7 个维度、多个城市、上百个指标的所有排列组合。

用户的一句「导一下交易数据」背后，需要问清楚的是：
1. **维度**——按城市看还是按营销线层级看？
2. **城市范围**——全部、直营城市、还是指定几个？
3. **指标**——有哪些具体字段（粗粒度/细粒度）？
4. **时间**——默认本月，或用户指定。

**这 4 道红线任一不明确，就停下来问。** 导错一次报表的成本，比问清楚高 10 倍。

## 当前支持的维度

> **MCP 服务端已完整支持全部 7 个统计维度：**
> 城市公司(5)、营销线层级(7)、行政区(51)、商圈(52)、小区(53)、经纪人(1)、子公司(17)。
> 所有维度均已上线，可按以下流程正常调用。

## 流程概览
```
[Step 0: 时间校准] → 确认维度 → 确认城市（必填，支持多选）→ [维度专属条件] → 确认指标类型和指标 → 确认时间范围 → 汇总确认 → 执行导出 → 发送 Excel 文件给用户下载
```

## ⚡ 快速路径（条件齐全时直接走此路径）

[时间校准] → 维度 → 城市 → [维度专属条件] → 指标类型 → 指标 → 时间 → 汇总确认 → 执行导出 → 发送文件
参数：`brandId`（来自 `brand_select`）/ `statisticsScope`（5/7/51/52/53/1/17）/ `branchIds` / `agentCodeQueries` / `startTime` / `endTime` + 维度专属参数
工具：`statement_query`（辅助查询）+ `count_all_statement`（数据导出）
文件：`数据指标报表_{维度}_{时间范围}_{YYYY-MM-DD_HHMMSS}.xlsx`

---

## Step 0：时间校准（含时间表达时触发，静默执行）

用户消息含以下任意时间表达 → 立即执行，不与用户交互：

> **相对时间词**：今天 / 昨天 / 前天 / 明天 / 后天 / 本周 / 上周 / 下周 / 本月 / 上月 / 下月 / 今年 / 去年 / 最近 / 近 X 天 / 本季度 / 上季度 / 下季度
>
> **省略年份表达**：X 号 / X 日 / 周 X / 星期 X / X 月 / Q1~Q4 / X 季度 / 月初 / 月中 / 月底 / 上旬 / 中旬 / 下旬 / 上半年 / 下半年

```
get_current_time()  // 获取真实年月日，作为后续所有日期计算的唯一基准
```

⛔ 上下文中没有 `get_current_time` 返回结果时，不得生成任何包含年份的日期。完成后进入 Step 1。

---

## Step 1：确认统计维度

向用户确认要按什么维度查看数据。提供选项：

> 请问您想按哪个维度查看数据？
> 1. 城市公司（最常用）
> 2. 营销线层级
> 3. 行政区
> 4. 商圈
> 5. 小区
> 6. 经纪人
> 7. 子公司

- 如果用户明确说了维度，直接采用
- 如果用户说"默认"或不确定，使用"城市公司"维度
- 记住用户选择的维度，后续步骤会用到

**维度与 statisticsScope 映射**（内部使用，不要告知用户）：
城市公司=5, 营销线层级=7, 行政区=51, 商圈=52, 小区=53, 经纪人=1, 子公司=17

## Step 2：确认城市范围

### 前置：获取品牌ID（每次导出必须先执行）

```
brand_select()
```

> 返回 Brand 选择器：
> - [1] UClaw
>
> 已自动为您选中：UClaw

`brandId` 是 `statement_query` 和 `count_all_statement` 的必填参数，后续所有调用均需传入。

根据用户意图的**三种场景**分别调用（均须传 `brandId`）：

### 场景 A：用户说"所有城市"/"全部城市"（含非直营）

不传 preset 和 keyword，返回 ERP 全量城市列表：
```
statement_query({ action: "get_branches", brandId: "品牌ID" })
```

### 场景 B：用户要看直营城市（最常用）

```
statement_query({ action: "get_branches", brandId: "品牌ID", preset: "直营" })
```

向用户确认：
> 当前直营城市共 N 个：[列出城市名]。
> 您需要查看全部直营城市还是指定某几个？

- 用户说"全部" → 使用返回的全部 branchId
- 用户指定直营城市名 → 从结果中筛选匹配的 branchId

### 场景 C：用户提到非直营城市或不确定城市类型

使用 keyword 探索性搜索：
```
statement_query({ action: "get_branches", brandId: "品牌ID", keyword: "城市名" })
```

> ⚠️ 如果返回多条相似结果，**必须列出让用户确认选择**，禁止自动选取第一个。
> ⚠️ 禁止用 keyword 搜索已知的直营城市（应走场景 B）。

## Step 3：维度专属条件

根据用户在 Step 1 选择的维度，执行对应的条件收集分支。

### 3a. 城市公司（statisticsScope=5）

无需额外条件，直接跳到 Step 4。

### 3b. 营销线层级（statisticsScope=7）

**① 获取营销线层级选项：**
```
statement_query({ action: "get_hierarchies", brandId: "品牌ID", branchIds: [选中的branchIds] })
```
> ⚠️ `branchIds` **必传且不能为空数组**，否则服务端会返回错误「get_hierarchies 需要提供 branchIds 参数」。
> 无论城市数量多少，都必须把 Step 2 确定的完整 branchIds 数组传入。

向用户展示：
> 可选的营销线层级：
> - 分公司总经理
> - 区域总经理
> - 城市总监
> - ...
>
> 请选择一个或多个层级（必选）。

**② 获取管理人员列表：**
用户选择层级后，获取管理人员：
```
statement_query({
  action: "get_store_managers",
  brandId: "品牌ID",
  branchIds: [选中的branchIds],
  bizlineIds: [选中层级的key值]
})
```

向用户确认：
> 该层级下共有 XX 位管理人员。
> 需要筛选特定人员还是全部导出？

- 用户说"全部" → 不传 storeManagerIds（Gateway 自动选全部）
- 用户指定人员 → 从结果中匹配对应的 key 值

### 3c. 行政区（statisticsScope=51）

无需额外条件（行政区本身是结果维度，不是筛选条件），直接跳到 Step 4。

> ⚠️ 注意：此维度要求 branchIds 必须非空。

### 3d. 商圈（statisticsScope=52）

> ⚠️ 此维度要求 branchIds 必须非空。

**可选条件（仅当用户选了 1 个城市时）：**

如果 branchIds 只有 1 个城市，可以进一步筛选行政区：

```
statement_query({ action: "get_districts", brandId: "品牌ID", branchIds: [唯一的branchId] })
```

向用户展示：
> 该城市下有以下行政区：XX区、YY区、ZZ区…
> 需要筛选特定行政区吗？还是查看全部？

- 用户不选或说"全部" → 不传 districtCodes
- 用户指定行政区 → 从结果中匹配对应的 code 值

如果 branchIds 有多个城市，则不支持选行政区，直接跳到 Step 4。

### 3e. 小区（statisticsScope=53）

> ⚠️ 此维度要求 branchIds 必须非空。
> ⚠️ 小区维度不支持选择时间范围，仅查截止当前的数据。

**可选条件（仅当用户选了 1 个城市时）：**

① 选择行政区（同 3d）：
```
statement_query({ action: "get_districts", brandId: "品牌ID", branchIds: [唯一的branchId] })
```

向用户展示行政区列表，询问是否筛选。

② 如果用户选了行政区，还可以进一步选择商圈：
```
statement_query({
  action: "get_trading_areas",
  brandId: "品牌ID",
  branchIds: [唯一的branchId],
  districtCodes: [选中的行政区code]
})
```

向用户展示：
> 该行政区下有以下商圈：A商圈、B商圈、C商圈…
> 需要筛选特定商圈吗？

- 用户不选或说"全部" → 不传 tradingAreaIds
- 用户指定商圈 → 从结果中匹配对应的 code 值

如果 branchIds 有多个城市，则不支持选行政区和商圈，直接跳到 Step 4。

### 3f. 经纪人（statisticsScope=1）

向用户确认筛选条件：

> 经纪人维度支持以下筛选：
> - 员工状态：在职（默认）/ 离职
> - 账号状态：启用（默认）/ 禁用
> - 门店营业状态：营业中（默认，不传即只查营业中）/ 全部 / 指定状态（需通过 `get_operating_statuses` 获取选项）
> - 入职时间范围：全部（默认）/ 指定起止日期
>
> 使用默认值还是需要调整？

- 默认 → status="1", isEnabled="1"（`operatingStatuses` 不传=服务端默认 `["1"]` 即营业中）
- 用户调整 → 按用户选择设置
- 门店营业状态 → 调用 `statement_query({ action: "get_operating_statuses", brandId: "品牌ID" })` 获取选项；用户说「全部」→ 不传该参数或传空数组；用户指定状态 → 传对应 val 字符串数组（如 `["1","2"]`）
- 入职时间 → 用户指定日期后用 `date_to_timestamp` 转换，传入 `entryStartTime` 和 `entryEndTime`

> ⚠️ 注意：如果用户未选城市（branchIds 为空），系统会自动查询全部城市。

### 3g. 子公司（statisticsScope=17）

**可选条件（仅当用户选了 1 个城市时）：**

```
statement_query({ action: "get_sub_branches", brandId: "品牌ID", branchIds: [唯一的branchId] })
```

向用户确认：
> 该城市下有以下子公司：XXX装饰公司、YYY装饰公司...
> 需要筛选特定子公司吗？

- 用户不选或说"全部" → 不传 subBranchIds
- 用户指定子公司 → 匹配对应的 subBranchId 值

如果 branchIds 有多个城市，则不支持选子公司，直接跳到 Step 4。

---

## Step 4：选择统计指标

### Step 4.0：确认指标类型

> ⚠️ 不同指标类型对应不同的 `get_*_statistics_targets` action，先确认类型再获取指标列表。

**指标类型选项：**

| 类型 | indicatorType 值 | 说明 | 支持维度 |
|---|---|---|---|
| 实时指标 | `realtime`（默认） | 实时计算，最常用的业务指标 | 全部 7 种维度 |
| 离线计算指标 | `offline` | T+1 离线汇总，适合大批量历史数据 | 仅城市公司(5)、营销线层级(7) |
| 自定义计算指标 | `customize` | 用户自定义口径 | 仅城市公司(5)、营销线层级(7) |
| 优卖离线指标 | `usell_offline` | 优卖业务专属离线指标 | 仅城市公司(5)、营销线层级(7) |

- 用户没有特别指定 → 使用 `realtime`（不传 `indicatorType` 参数）
- 用户说"离线指标"/"T+1 数据" → `offline`
- 用户说"自定义指标" → `customize`
- 用户说"优卖离线"/"优卖指标" → `usell_offline`

> 确认指标类型后，进入 Step 4a 获取指标大类。使用哪种指标类型，就调用对应的 `get_*_statistics_targets` action。

### 4a. 获取指标大类

根据用户选择的指标类型，调用对应的 action 获取指标分类列表：

| 指标类型 | 调用 action |
|---|---|
| realtime（默认） | `get_statistics_targets` |
| offline | `get_offline_statistics_targets` |
| customize | `get_customize_statistics_targets` |
| usell_offline | `get_usell_offline_statistics_targets` |

向用户展示大类名称列表：
> 可选的指标分类有：
> 人事指标、交易数据、绑定指标、IM指标、虚拟号指标、房源库存指标...
>
> 您对哪些类别感兴趣？可以选择一个或多个。

### 4b. 获取具体指标

用户选择了类别后，获取该类下的具体指标：
```
statement_query({ action: "get_statistics_targets", brandId: "品牌ID", statisticsScope: [维度数字], topName: "交易数据" })
```

向用户展示具体指标：
> 「交易数据」下有以下指标：
> - 签单量（含子项：合计/租赁/代办/买卖/托管/新房）
> - 人均签单
> - 应收佣金
> - ...
>
> 您需要导出哪些？可以说"全部"或选择具体的。

**⚠️ 关键规则：按用户表达的最细粒度传 code**

- **用户说"全部"或说了大类名称（如"房源库存指标"）** → 必须传入该大类下返回的 **所有** 父级 code，一个都不能漏。例如"房源库存指标"有 15 个指标（55/56/57/59/60/61/62/63/64/66/73/67/68/970/971），必须全部传入。
- **用户说父级指标**（如"上架房源数"、"签单量"）且没有指定子项 → 传父级 code。Gateway 会导出该父级下全部子项。
- **用户明确指定子项/业务口径**（如"上架房源数-二手房"、"签单量-买卖"）→ 必须传对应 childNodes 中的子项 code，不要传父级 code。
- 如果同时能匹配父级和子项，以用户说的最细粒度为准；除非用户说"全部"、"合计"或明确要整个父级指标，否则不要自动扩大到父级。
- **严禁**只传第一个 code 或随意挑选部分 code。

**正确示例 1**（用户说"导出房源库存指标"）：
```
agentCodeQueries: ["55","56","57","59","60","61","62","63","64","66","73","67","68","970","971"]
```

**错误示例 1**（只传了一个）：
```
agentCodeQueries: ["55"]  ← 错！漏掉了其余14个指标
```

**正确示例 2**（用户说"房源库存指标-上架房源数-二手房"）：
```
// get_statistics_targets 返回：上架房源数 code=55，childNodes 中二手房 code=301
agentCodeQueries: ["301"]
```

**错误示例 2**（传了父级）：
```
agentCodeQueries: ["55"]  ← 错！这会导出上架房源数下的全部子项，不是单独的二手房
```

### 4c. 跳过指标选择

如果用户说"用默认指标"或"不需要自定义"，则不传 agentCodeQueries，系统会使用默认的 20 项指标。

## Step 5：确认时间范围

> ⚠️ 如果是小区维度（statisticsScope=53），跳过此步——小区维度不支持选时间，仅查截止当前数据。

> 查询时间范围默认为本月第一天到昨天。需要调整吗？

- 用户没有特殊要求 → 使用默认，不传 startTime/endTime
- 用户指定了日期 → 用 `date_to_timestamp` 转换后传入
- 最大时间跨度 365 天，超出时提示用户缩短范围
- ⚠️ **含相对时间词时，Step 0 已完成 `get_current_time` 调用；若 Step 0 被跳过，此处立即补调**

## Step 6：汇总确认

将所有收集到的条件汇总展示给用户：

> 确认您的查询条件：
> - 统计维度：城市公司
> - 城市范围：全部直营城市
> - 统计指标：交易数据 → 签单量、交易数据 → 人均签单
> - 时间范围：2026年4月1日 ~ 2026年4月27日
>
> 确认导出吗？

**营销线层级维度的汇总示例：**
> 确认您的查询条件：
> - 统计维度：营销线层级
> - 城市范围：昆明、广州、贵阳
> - 营销线层级：分公司总经理、区域总经理
> - 管理人员：全部
> - 统计指标：交易数据 → 签单量
> - 时间范围：2026年4月1日 ~ 2026年4月27日
>
> 确认导出吗？

用户确认后进入 Step 7。

## Step 7：执行导出

调用导出工具：
```
count_all_statement({
  brandId: "品牌ID",                       // 必填，来自 brand_select
  statisticsScope: 5,
  branchIds: ["593372592860440704", ...],
  agentCodeQueries: ["101", "108", "55", "56", ...],  // 传所有需要的父级 code
  startTime: 1774972800000,
  endTime: 1777132799999
})
```

**营销线层级维度示例：**
```
count_all_statement({
  brandId: "品牌ID",                       // 必填，来自 brand_select
  statisticsScope: 7,
  branchIds: ["xxx", "yyy", "zzz"],
  bizlineIds: ["层级key1", "层级key2"],             // 营销线层级维度必传
  storeManagerIds: ["id1", "id2", ...],              // 不传=全选
  // indicatorType="offline"/"usell_offline" 时需传 marketerIds（从 get_store_managers 返回的 bizlineId 字段）
  agentCodeQueries: ["55","56","57","59","60",...],   // 必须传完整列表
  startTime: 1774972800000,
  endTime: 1777132799999
})
```

**行政区维度示例：**
```
count_all_statement({
  brandId: "品牌ID",                       // 必填，来自 brand_select
  statisticsScope: 51,
  branchIds: ["深圳的branchId"],
  agentCodeQueries: ["101", "108", ...],
  startTime: 1774972800000,
  endTime: 1777132799999
})
```

**商圈维度示例（含行政区筛选）：**
```
count_all_statement({
  brandId: "品牌ID",                       // 必填，来自 brand_select
  statisticsScope: 52,
  branchIds: ["昆明的branchId"],
  districtCodes: ["530103"],                         // 可选：筛选指定行政区
  agentCodeQueries: ["55","56","57",...],
  startTime: 1774972800000,
  endTime: 1777132799999
})
```

**小区维度示例（含行政区+商圈筛选，不传时间）：**
```
count_all_statement({
  brandId: "品牌ID",                       // 必填，来自 brand_select
  statisticsScope: 53,
  branchIds: ["昆明的branchId"],
  districtCodes: ["530103"],                         // 可选
  tradingAreaIds: ["商圈code1", "商圈code2"],        // 可选
  agentCodeQueries: ["55","56","57",...]
  // ⚠️ 小区维度不传 startTime / endTime
})
```

**经纪人维度示例：**
```
count_all_statement({
  brandId: "品牌ID",                       // 必填，来自 brand_select
  statisticsScope: 1,
  branchIds: ["广州的branchId"],
  agentCodeQueries: ["101", "108", ...],
  status: "1",                                       // 1=在职，2=离职
  isEnabled: "1",                                    // 1=启用，0=禁用
  operatingStatuses: ["1"],                          // 可选：不传=服务端默认["1"]仅营业中；值来自 get_operating_statuses
  entryStartTime: 1672502400000,                     // 可选：入职开始时间
  entryEndTime: 1703980800000,                       // 可选：入职结束时间
  startTime: 1774972800000,
  endTime: 1777132799999
})
```

**子公司维度示例：**
```
count_all_statement({
  brandId: "品牌ID",                       // 必填，来自 brand_select
  statisticsScope: 17,
  branchIds: ["昆明的branchId"],
  subBranchIds: ["子公司id1"],                       // 可选：不传=全选
  agentCodeQueries: ["55","56","57",...],
  startTime: 1774972800000,
  endTime: 1777132799999
})
```

## Step 8：发送 Excel 文件给用户下载

### 8a. 返回文件（必做）

> ✅ 导出成功！
> - 共 **22** 条城市公司数据
> - 文件已保存至：`数据指标报表_城市公司_20260401-20260427_2026-04-27_242424.xlsx`
> 文件已准备好，请查收下载。

### 8b. 是否读取 Excel 数据展示（条件分支）

导出成功后，根据以下条件判断是否自动读取 Excel 内容展示给用户：

**触发读取（满足任一）：**
- ✅ 数据行数 ≤ 50 行（默认读取并展示关键数据）
- ✅ 用户明确要求：「看看数据」「帮我解读」「分析一下」「数据怎么样」「结果是什么」
- ✅ 用户问了具体问题（如「哪个城市签单量最高」「排名前 5 的是哪些」）

**不触发读取（满足任一）：**
- ❌ 数据行数 > 50 行（除非用户明确要求解读）
- ❌ 用户明确说「只要文件」「不用解读」「直接给我文件就行」
- ❌ 批量多城市导出（仅返回文件列表汇总，不逐一读取）

### 8c. 读取后的展示格式

触发读取时，按以下格式展示：

> 📊 **数据概览（前 10~50 行）：**
>
> | 城市公司 | 签单量 | 应收佣金 | ... |
> |---------|---------|---------|-----|
> | 优居南宁 | 156 | 234,000 | ... |
> | 优居广州 | 89 | 127,000 | ... |
> | ... | ... | ... | ... |
>
> 💡 **数据观察**：签单量最高的城市是 XX（156 单），最低的是 YY（12 单）。整体呈现 XX 趋势。
>
> 如需查看完整数据或更深入分析，请告诉我。

**展示规则：**
- 表格展示前 10~50 行（数据不足时全部展示）
- 附 1~5 句数据观察（极值、排名、趋势、对比、占比）
- 末尾提示可继续追问

---

## 🔁 后续/重复导出规则

当用户在成功导出后继续提出：
- "把其他城市也导一份"
- "换个城市再导一次"
- "照这个格式再导 XX「XX」XX"

**必须严格遵守以下规则**：

✅ `agentCodeQueries` 必须与上一次成功导出使用的**完全相同**（同样的 code 列表、同样的数量，原样复用数组）
✅ `statisticsScope`、`indicatorType` 必须与上一次相同
🔄 仅 `branchIds`、`bizlineIds`、`storeManagerIds`、`marketerIds`（indicatorType 为 offline/usell_offline 且维度=7 时）、`districtCodes`、`tradingAreaIds`、`subBranchIds` 需要根据新城市重新通过 `statement_query` 查询

**严禁事项**：
- ❌ 禁止从上下文中随意挑选部分 code
- ❌ 禁止只传第一个 code
- ❌ 禁止重新执行 Step 4·选择指标（差异化指标会导致报表列不一致）

> ❌ **关键反模式**：重复导出时**绝不重新走 Step 4 选指标**，以避免两份报表列不一致。

**正确示例**：
```
// 上一次导出广州城市，agentCodeQueries=["55","56","57","59","60","61","62","63","64","66","73","67","68","970","971"]
// 用户说：把深圳也导一份

// ❌ 错误做法：重新走 Step 1-6 让用户选指标
// ✅ 正确做法：
statement_query({ action: "get_branches", brandId: "品牌ID", preset: "直营", keyword: "深圳" })
// 仅替换 branchIds，agentCodeQueries 原样复用
count_all_statement({
  brandId: "品牌ID",                  // 与上次相同
  statisticsScope: 5,          // 与上次相同
  branchIds: ["深圳的branchId"],
  agentCodeQueries: ["55","56","57","59","60","61","62","63","64","66","73","67","68","970","971"]
  // ▲ 原样复用，一个 code 都不能漏
})
```

---

## 各维度条件速查表

| 维度 | statisticsScope | 必填条件 | 可选条件 | 条件获取 action | 特殊规则 |
|------|----------------|---------|---------|----------------|---------|
| 城市公司 | 5 | branchIds | — | — | 不选城市可用全部/直营全部 |
| 营销线层级 | 7 | branchIds, bizlineIds | storeManagerIds, marketerIds | get_hierarchies → get_store_managers | 不选管理人员=全选；marketerIds 仅 indicatorType 为 offline/usell_offline 时需传 |
| 行政区 | 51 | branchIds | — | — | branchIds 必须非空 |
| 商圈 | 52 | branchIds | districtCodes | get_districts | districtCodes 仅当 branchIds.length==1 时可选 |
| 小区 | 53 | branchIds | districtCodes, tradingAreaIds | get_districts → get_trading_areas | 不支持选时间；仅当 branchIds.length==1 时可选行政区/商圈 |
| 经纪人 | 1 | branchIds | status, isEnabled, operatingStatuses, entryStartTime/entryEndTime | get_operating_statuses | 默认在职+启用；不选城市=全部城市 |
| 子公司 | 17 | branchIds | subBranchIds | get_sub_branches | subBranchIds 仅当 branchIds.length==1 时可选 |

---

## 💬 完整对话范例

完整对话范例见 [sop-statement-examples.md](examples/sop-statement-examples.md)。

---

## 🛟 异常 & 降级

| 场景 | 话术 |
|---|---|
| get_hierarchies 报 branchIds 必传 | > 数据范围缺少，请先告诉我要看哪几个城市。 |
| get_districts / get_trading_areas / get_sub_branches 报 branchIds 长度不为 1 | > 该筛选条件仅支持选择单个城市时使用。您当前选了多个城市，需要切换为单城市查看吗？ |
| 交互式搜索返回多条相似城市 | > 找到以下匹配的城市：A、B、C。您要哪一个？（禁止自动选第一条） |
| 用户指定了不在直营的城市 | > 这个城市不在直营范围内。要用全量城市搜索吗？ |
| 小区维度用户追问时间范围 | > 小区维度仅支持查看截止当前的数据，不支持选时间。 |
| 超时 | > 这次查询时间较长，建议缩小范围（比如减少城市数或缩短时间跨度）后重试。 |
| 时间跨度超 365 天 | > 单次最多查询 365 天，请缩短时间范围后重新导出。 |
| 返回空数据 | > 该时间段内没有相关数据。您可以试试调整时间范围或切换维度 / 城市。 |

通用降级话术见 [common/common-expressions.md § 12](../common/common-expressions.md)。
