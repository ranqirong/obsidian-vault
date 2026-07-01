# 企业微信智能表格管理规则

**规则生效时间**: 2026-06-03
**最后更新**: 2026-06-04 15:00
**适用范围**: 所有通过企业微信创建、读取、写入智能表格的操作

---

## ⚠️ 强制读取规则

**每次执行创建智能表格操作前，必须先读取本文档！**

```
read /root/.openclaw/workspace/memory/wecom-smartsheet-rules.md
```

---

## 核心原则

### 必须使用"优居数据"应用号
- **CorpID**: `ww08599edfddb8a7f7`
- **CorpSecret**: `9JC0zgRmhlZdtLR3cotpfilHEKTOeJ-mliH-SC-nlo8`
- **AgentId**: 1000072
- **应用名称**: 优居数据

### 禁止使用MCP
- ❌ **禁止**使用 `wecom_mcp` 工具操作智能表格
- ✅ **必须**使用原生 HTTP API (curl 或 Python urllib.request/requests)

---

## 一、创建智能表格

### 1.1 获取 Access Token

```bash
curl -s "https://qyapi.weixin.qq.com/cgi-bin/gettoken?corpid=ww08599edfddb8a7f7&corpsecret=9JC0zgRmhlZdtLR3cotpfilHEKTOeJ-mliH-SC-nlo8"
```

**响应**:
```json
{
  "errcode": 0,
  "errmsg": "ok",
  "access_token": "TOKEN_HERE",
  "expires_in": 7200
}
```

### 1.2 创建智能表格

```bash
curl -s -X POST "https://qyapi.weixin.qq.com/cgi-bin/wedoc/create_doc?access_token=TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"doc_type": 10, "doc_name": "表格名称"}'
```

**参数说明**:
| 参数 | 类型 | 说明 |
|------|------|------|
| doc_type | int | 固定传 `10`（智能表格） |
| doc_name | string | 文档名称，最多255字符 |

**响应**:
```json
{
  "url": "https://doc.weixin.qq.com/smartsheet/s3_...",
  "docid": "dchxxxxxxxxxxxxxxxx",
  "errcode": 0,
  "errmsg": "ok"
}
```

**⚠️ 重要**: `doc_type=10` 是智能表格，`doc_type=4` 是普通表格，不要搞错！

### 1.3 添加管理员

**必须**将 `ranqirong` 添加为管理员（auth=7）：

```bash
curl -s -X POST "https://qyapi.weixin.qq.com/cgi-bin/wedoc/mod_doc_member?access_token=TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "docid": "DOCID_HERE",
    "update_file_member_list": [
      {"type": 1, "auth": 7, "userid": "ranqirong"}
    ]
  }'
```

**权限说明**:
- `auth=7`: 管理员权限
- `type=1`: 用户类型

---

## 二、子表管理

### 2.1 获取子表列表

新建智能表格文档默认含一个子表，通过此接口获取 sheet_id：

```bash
curl -s -X POST "https://qyapi.weixin.qq.com/cgi-bin/wedoc/smartsheet/get_sheet?access_token=TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"docid": "DOCID_HERE"}'
```

**响应**:
```json
{
  "errcode": 0,
  "errmsg": "ok",
  "sheet_list": [
    {"sheet_id": "q979lj", "title": "智能表1", "is_visible": true, "type": "smartsheet"}
  ]
}
```

### 2.2 重命名子表

```bash
curl -s -X POST "https://qyapi.weixin.qq.com/cgi-bin/wedoc/smartsheet/update_sheet?access_token=TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "docid": "DOCID_HERE",
    "properties": {"sheet_id": "SHEET_ID", "title": "新名称"}
  }'
```

### 2.3 添加子表

仅在需要多个子表时才调用：

```bash
curl -s -X POST "https://qyapi.weixin.qq.com/cgi-bin/wedoc/smartsheet/add_sheet?access_token=TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "docid": "DOCID_HERE",
    "properties": {"title": "新子表名称"}
  }'
```

⚠️ **新建子表自带5个默认字段**（文本、单选、人员、数字、日期），需要先处理这些字段（见下方"处理默认字段"章节）。

### 2.4 删除子表

```bash
curl -s -X POST "https://qyapi.weixin.qq.com/cgi-bin/wedoc/smartsheet/delete_sheet?access_token=TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"docid": "DOCID_HERE", "sheet_id": "SHEET_ID"}'
```

---

## 三、字段管理

### 3.1 获取字段列表

```bash
curl -s -X POST "https://qyapi.weixin.qq.com/cgi-bin/wedoc/smartsheet/get_fields?access_token=TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"docid": "DOCID_HERE", "sheet_id": "SHEET_ID"}'
```

### 3.2 添加字段

```bash
curl -s -X POST "https://qyapi.weixin.qq.com/cgi-bin/wedoc/smartsheet/add_fields?access_token=TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "docid": "DOCID_HERE",
    "sheet_id": "SHEET_ID",
    "fields": [{"field_title": "字段名", "field_type": "类型"}]
  }'
```

### 3.3 ⚠️ 处理默认字段（关键！）

**新建智能表格文档**时，默认子表自带5个字段：

| field_title | field_type | field_id示例 |
|-------------|------------|-------------|
| 文本 | FIELD_TYPE_TEXT | f04Gwj |
| 单选 | FIELD_TYPE_SINGLE_SELECT | ftQMc5 |
| 人员 | FIELD_TYPE_USER | ftk5Tx |
| 数字 | FIELD_TYPE_NUMBER | ffFwIh |
| 日期 | FIELD_TYPE_DATE_TIME | fn8TJd |

**处理流程**:

1. 调用 `get_fields` 获取所有默认字段的 field_id
2. 保留你需要的字段类型，用 `update_fields` 重命名为你想要的字段名
3. 不需要的字段用 `delete_fields` 删除
4. 然后用 `add_fields` 添加其余字段

**示例**（重命名"文本"为"战区"，删除"单选"+"人员"+"数字"，重命名"日期"为"汇报日期"）:

```python
# 1. 重命名"文本"字段
update_fields(docid, sheet_id, [
    {"field_id": "f04Gwj", "field_title": "战区", "field_type": "FIELD_TYPE_TEXT"}
])

# 2. 重命名"日期"字段
update_fields(docid, sheet_id, [
    {"field_id": "fn8TJd", "field_title": "汇报日期", "field_type": "FIELD_TYPE_DATE_TIME"}
])

# 3. 删除不需要的字段
delete_fields(docid, sheet_id, ["ftQMc5", "ftk5Tx", "ffFwIh"])

# 4. 添加其余字段
add_fields(docid, sheet_id, [其余字段定义...])
```

### 3.4 更新字段

只能改名，不能改类型（field_type 必须传原始类型）：

```bash
curl -s -X POST "https://qyapi.weixin.qq.com/cgi-bin/wedoc/smartsheet/update_fields?access_token=TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "docid": "DOCID_HERE",
    "sheet_id": "SHEET_ID",
    "fields": [
      {"field_id": "FIELD_ID", "field_title": "新名称", "field_type": "原始类型"}
    ]
  }'
```

### 3.5 删除字段

```bash
curl -s -X POST "https://qyapi.weixin.qq.com/cgi-bin/wedoc/smartsheet/delete_fields?access_token=TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "docid": "DOCID_HERE",
    "sheet_id": "SHEET_ID",
    "field_ids": ["FIELD_ID_1", "FIELD_ID_2"]
  }'
```

### 3.6 字段类型详解

**常用字段类型**:

| field_type | 说明 | property（添加时是否需要） |
|-----------|------|--------------------------|
| `FIELD_TYPE_TEXT` | 文本 | 否 |
| `FIELD_TYPE_NUMBER` | 数字 | ⚠️ **需要 property_number** |
| `FIELD_TYPE_DATE_TIME` | 日期时间 | 否 |
| `FIELD_TYPE_SINGLE_SELECT` | 单选 | 建议带 property_single_select |
| `FIELD_TYPE_SELECT` | 多选 | 建议带 property_select |
| `FIELD_TYPE_USER` | 人员 | 否 |
| `FIELD_TYPE_CHECKBOX` | 复选框 | 否 |
| `FIELD_TYPE_URL` | 链接 | 否 |
| `FIELD_TYPE_PROGRESS` | 进度(0-100) | 否 |
| `FIELD_TYPE_PERCENTAGE` | 百分比 | 否 |
| `FIELD_TYPE_CURRENCY` | 货币 | 否 |
| `FIELD_TYPE_PHONE_NUMBER` | 手机号 | 否 |
| `FIELD_TYPE_EMAIL` | 邮箱 | 否 |
| `FIELD_TYPE_IMAGE` | 图片 | 否 |
| `FIELD_TYPE_ATTACHMENT` | 附件 | 否 |
| `FIELD_TYPE_LOCATION` | 位置 | 否 |
| `FIELD_TYPE_BARCODE` | 条码 | 否 |

### 3.7 ⚠️ 数字字段必须带 property_number

**原生API添加数字字段时，必须带 `property_number` 属性，否则会报 `Smartsheet invalid number field` 错误！**

```json
{
  "field_title": "本月签约目标（家）",
  "field_type": "FIELD_TYPE_NUMBER",
  "property_number": {"decimal_places": 0}
}
```

**完整示例**:
```json
{
  "docid": "DOCID",
  "sheet_id": "SHEET_ID",
  "fields": [
    {
      "field_title": "本月签约目标（家）",
      "field_type": "FIELD_TYPE_NUMBER",
      "property_number": {"decimal_places": 0, "use_separate": false}
    },
    {
      "field_title": "业绩（万元）",
      "field_type": "FIELD_TYPE_NUMBER",
      "property_number": {"decimal_places": 2}
    }
  ]
}
```

**参数说明**:
- `decimal_places`: 小数位数（0=整数）
- `use_separate`: 是否使用千位分隔符（true/false）

### 3.8 添加字段批量建议

单次添加字段数量较多时，建议分批（每批10个），避免超时或失败：

```python
fields = [...] # 所有字段
for i in range(0, len(fields), 10):
    batch = fields[i:i+10]
    add_fields(docid, sheet_id, batch)
```

---

## 四、记录管理

### 4.1 添加记录（⚠️ 有Bug）

**注意**: `add_records` API 有bug，添加后 values 为空，需要使用 `update_records` 更新。

```bash
# 步骤1: 添加空记录
curl -s -X POST "https://qyapi.weixin.qq.com/cgi-bin/wedoc/smartsheet/add_records?access_token=TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "docid": "DOCID_HERE",
    "sheet_id": "SHEET_ID",
    "key_type": "CELL_VALUE_KEY_TYPE_FIELD_TITLE",
    "records": [{"fields": {}}]
  }'
```

### 4.2 更新记录（推荐方式）

```bash
curl -s -X POST "https://qyapi.weixin.qq.com/cgi-bin/wedoc/smartsheet/update_records?access_token=TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "docid": "DOCID_HERE",
    "sheet_id": "SHEET_ID",
    "key_type": "CELL_VALUE_KEY_TYPE_FIELD_TITLE",
    "records": [
      {
        "record_id": "RECORD_ID",
        "values": {
          "战区": [{"type": "text", "text": "重庆战区"}],
          "本月签约目标（家）": 10,
          "汇报日期": "2026-06-04"
        }
      }
    ]
  }'
```

### 4.3 获取记录

```bash
curl -s -X POST "https://qyapi.weixin.qq.com/cgi-bin/wedoc/smartsheet/get_records?access_token=TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "docid": "DOCID_HERE",
    "sheet_id": "SHEET_ID",
    "key_type": "CELL_VALUE_KEY_TYPE_FIELD_TITLE",
    "limit": 100
  }'
```

### 4.4 删除记录

```bash
curl -s -X POST "https://qyapi.weixin.qq.com/cgi-bin/wedoc/smartsheet/delete_records?access_token=TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "docid": "DOCID_HERE",
    "sheet_id": "SHEET_ID",
    "record_ids": ["RECORD_ID_1", "RECORD_ID_2"]
  }'
```

### 4.5 记录值格式规则

| 字段类型 | values 格式 | 示例 |
|---------|------------|------|
| 文本(TEXT) | `[{"type": "text", "text": "内容"}]` | `[{"type": "text", "text": "重庆战区"}]` |
| 数字(NUMBER) | 直接传数字 | `10` 或 `0.5` |
| 日期时间(DATE_TIME) | 日期字符串 | `"2026-06-04"` |
| 单选(SINGLE_SELECT) | `[{"text": "选项"}]` | `[{"text": "已完成"}]` |
| 多选(SELECT) | `[{"text": "选项"}]` | `[{"text": "A"}, {"text": "B"}]` |
| 复选框(CHECKBOX) | `true`/`false` | `true` |
| 人员(USER) | `[{"user_id": "userid"}]` | `[{"user_id": "ranqirong"}]` |
| 链接(URL) | `[{"type": "url", "text": "文本", "link": "https://..."}]` | - |
| 进度(PROGRESS) | 0-100的整数 | `75` |
| 百分比(PERCENTAGE) | 小数 | `0.65` |
| 货币(CURRENCY) | 数字 | `100.50` |

---

## 五、视图管理

### 5.1 添加视图

**API地址**: `POST https://qyapi.weixin.qq.com/cgi-bin/wedoc/smartsheet/add_view?access_token=TOKEN`

**请求参数**:

| 参数 | 类型 | 是否必须 | 说明 |
|------|------|---------|------|
| docid | string | 是 | 文档的docid |
| sheet_id | string | 是 | Smartsheet 子表ID |
| view_title | string | 是 | 视图标题 |
| view_type | string | 是 | 视图类型（见下表） |
| property_gantt | object | 否 | 甘特视图属性（添加甘特图时必填） |
| property_calendar | object | 否 | 日历视图属性（添加日历视图时必填） |

**视图类型 (ViewType)**:

| 枚举值 | 描述 |
|--------|------|
| `VIEW_TYPE_GRID` | 表格视图 |
| `VIEW_TYPE_KANBAN` | 看板视图 |
| `VIEW_TYPE_GALLERY` | 画册视图 |
| `VIEW_TYPE_GANTT` | 甘特视图 |
| `VIEW_TYPE_CALENDAR` | 日历视图 |
| `VIEW_TYPE_FORM` | **表单视图** ✅ |

**添加表单视图示例**:

```bash
curl -s -X POST "https://qyapi.weixin.qq.com/cgi-bin/wedoc/smartsheet/add_view?access_token=TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "docid": "DOCID_HERE",
    "sheet_id": "SHEET_ID",
    "view_title": "数据填报表单",
    "view_type": "VIEW_TYPE_FORM"
  }'
```

**响应**:
```json
{
  "errcode": 0,
  "errmsg": "ok",
  "view": {
    "view_id": "vDhldk",
    "view_title": "数据填报表单",
    "view_type": "VIEW_TYPE_FORM"
  }
}
```

### 5.2 甘特视图属性 (GanttViewProperty)

添加甘特图时必须传入 `property_gantt`：

```json
{
  "docid": "DOCID",
  "sheet_id": "SHEET_ID",
  "view_title": "项目甘特图",
  "view_type": "VIEW_TYPE_GANTT",
  "property_gantt": {
    "start_date_field_id": "日期字段ID",
    "end_date_field_id": "日期字段ID"
  }
}
```

### 5.3 日历视图属性 (CalendarViewProperty)

添加日历视图时必须传入 `property_calendar`：

```json
{
  "docid": "DOCID",
  "sheet_id": "SHEET_ID",
  "view_title": "日程日历",
  "view_type": "VIEW_TYPE_CALENDAR",
  "property_calendar": {
    "start_date_field_id": "日期字段ID",
    "end_date_field_id": "日期字段ID"
  }
}
```

**注意**: start_date_field_id 和 end_date_field_id 必须是 `FIELD_TYPE_DATE_TIME` 类型的字段ID。

---

## 六、完整操作清单

### 6.1 创建智能表格完整流程

```
步骤1: 获取 access_token
  → POST /cgi-bin/gettoken

步骤2: 创建智能表格 (doc_type=10)
  → POST /cgi-bin/wedoc/create_doc
  → 返回 docid 和 url

步骤3: 添加 ranqirong 为管理员
  → POST /cgi-bin/wedoc/mod_doc_member
  → auth=7 (管理员权限)

步骤4: 获取默认子表信息
  → POST /cgi-bin/wedoc/smartsheet/get_sheet
  → 返回 sheet_id

步骤5: 获取默认字段列表
  → POST /cgi-bin/wedoc/smartsheet/get_fields
  → 返回5个默认字段的 field_id

步骤6: 处理默认字段
  → update_fields: 重命名需要的字段
  → delete_fields: 删除不需要的字段

步骤7: 添加其余字段（分批，每批10个）
  → POST /cgi-bin/wedoc/smartsheet/add_fields
  → ⚠️ 数字字段必须带 property_number

步骤8: 创建视图（可选）
  → POST /cgi-bin/wedoc/smartsheet/add_view
  → view_type 可选: GRID/KANBAN/GALLERY/GANTT/CALENDAR/FORM
```

### 6.2 可用API接口汇总

| 操作 | API路径 | 方法 |
|------|---------|------|
| 获取token | `/cgi-bin/gettoken` | GET |
| 创建文档 | `/cgi-bin/wedoc/create_doc` | POST |
| 删除文档 | `/cgi-bin/wedoc/delete_doc` | POST |
| 修改成员权限 | `/cgi-bin/wedoc/mod_doc_member` | POST |
| 获取子表 | `/cgi-bin/wedoc/smartsheet/get_sheet` | POST |
| 添加子表 | `/cgi-bin/wedoc/smartsheet/add_sheet` | POST |
| 更新子表 | `/cgi-bin/wedoc/smartsheet/update_sheet` | POST |
| 删除子表 | `/cgi-bin/wedoc/smartsheet/delete_sheet` | POST |
| 获取字段 | `/cgi-bin/wedoc/smartsheet/get_fields` | POST |
| 添加字段 | `/cgi-bin/wedoc/smartsheet/add_fields` | POST |
| 更新字段 | `/cgi-bin/wedoc/smartsheet/update_fields` | POST |
| 删除字段 | `/cgi-bin/wedoc/smartsheet/delete_fields` | POST |
| 获取记录 | `/cgi-bin/wedoc/smartsheet/get_records` | POST |
| 添加记录 | `/cgi-bin/wedoc/smartsheet/add_records` | POST |
| 更新记录 | `/cgi-bin/wedoc/smartsheet/update_records` | POST |
| 删除记录 | `/cgi-bin/wedoc/smartsheet/delete_records` | POST |
| 添加视图 | `/cgi-bin/wedoc/smartsheet/add_view` | POST |

---

## 七、Python 完整示例

### 示例1: 创建智能表格 + 配置字段 + 创建表单视图

```python
#!/usr/bin/env python3
import urllib.request, json

CORP_ID = "ww08599edfddb8a7f7"
CORP_SECRET = "9JC0zgRmhlZdtLR3cotpfilHEKTOeJ-mliH-SC-nlo8"
ADMIN_USERID = "ranqirong"
BASE = "https://qyapi.weixin.qq.com/cgi-bin"

def get_token():
    url = f"{BASE}/gettoken?corpid={CORP_ID}&corpsecret={CORP_SECRET}"
    with urllib.request.urlopen(url) as resp:
        data = json.loads(resp.read())
    return data["access_token"]

def api_post(path, payload):
    data = json.dumps(payload, ensure_ascii=False).encode()
    req = urllib.request.Request(path, data=data, headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req) as resp:
        return json.loads(resp.read())

def main():
    token = get_token()
    
    # 1. 创建智能表格
    r = api_post(f"{BASE}/wedoc/create_doc?access_token={token}", {
        "doc_type": 10,
        "doc_name": "示例表格"
    })
    docid = r["docid"]
    doc_url = r.get("url", "")
    print(f"创建成功: {doc_url}")
    
    # 2. 添加管理员
    api_post(f"{BASE}/wedoc/mod_doc_member?access_token={token}", {
        "docid": docid,
        "update_file_member_list": [{"type": 1, "auth": 7, "userid": ADMIN_USERID}]
    })
    
    # 3. 获取默认子表
    r = api_post(f"{BASE}/wedoc/smartsheet/get_sheet?access_token={token}", {"docid": docid})
    sheet_id = r["sheet_list"][0]["sheet_id"]
    
    # 4. 获取默认字段
    r = api_post(f"{BASE}/wedoc/smartsheet/get_fields?access_token={token}", {
        "docid": docid, "sheet_id": sheet_id
    })
    for f in r["fields"]:
        print(f"  默认字段: {f['field_title']} ({f['field_id']}) - {f['field_type']}")
    
    # 5. 重命名需要的字段 + 删除不需要的
    # 6. 添加其余字段（注意数字字段必须带 property_number）
    # 7. 创建表单视图
    api_post(f"{BASE}/wedoc/smartsheet/add_view?access_token={token}", {
        "docid": docid,
        "sheet_id": sheet_id,
        "view_title": "数据填报表单",
        "view_type": "VIEW_TYPE_FORM"
    })
    
    print("完成！")

if __name__ == "__main__":
    main()
```

### 示例2: 写入数据到智能表格

```python
#!/usr/bin/env python3
import urllib.request, json

CORP_ID = "ww08599edfddb8a7f7"
CORP_SECRET = "9JC0zgRmhlZdtLR3cotpfilHEKTOeJ-mliH-SC-nlo8"
BASE = "https://qyapi.weixin.qq.com/cgi-bin"

def get_token():
    url = f"{BASE}/gettoken?corpid={CORP_ID}&corpsecret={CORP_SECRET}"
    with urllib.request.urlopen(url) as resp:
        return json.loads(resp.read())["access_token"]

def api_post(path, payload):
    data = json.dumps(payload, ensure_ascii=False).encode()
    req = urllib.request.Request(path, data=data, headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req) as resp:
        return json.loads(resp.read())

def main():
    token = get_token()
    docid = "YOUR_DOCID"
    sheet_id = "YOUR_SHEET_ID"
    
    # 1. 添加空记录
    r = api_post(f"{BASE}/wedoc/smartsheet/add_records?access_token={token}", {
        "docid": docid,
        "sheet_id": sheet_id,
        "key_type": "CELL_VALUE_KEY_TYPE_FIELD_TITLE",
        "records": [{"fields": {}}]
    })
    record_id = r["records"][0]["record_id"]
    
    # 2. 更新记录（真正写入数据）
    api_post(f"{BASE}/wedoc/smartsheet/update_records?access_token={token}", {
        "docid": docid,
        "sheet_id": sheet_id,
        "key_type": "CELL_VALUE_KEY_TYPE_FIELD_TITLE",
        "records": [{
            "record_id": record_id,
            "values": {
                "战区": [{"type": "text", "text": "重庆战区"}],
                "本月签约目标（家）": 10,
                "汇报日期": "2026-06-04"
            }
        }]
    })
    
    print("数据写入完成！")

if __name__ == "__main__":
    main()
```

---

## 八、已创建的智能表格

### 智能表格对应表（注册表）
| 属性 | 值 |
|------|-----|
| **表名称** | 智能表格对应表 |
| **docid** | dchQnnUOPUon6BQy0D7fKpZJpaxIwZwSO6RawvUczCaDgLKw_p-mK_hwlcRRWnSDZv4j6A4WOdGNC0CiBjyvGR7Q |
| **链接** | https://doc.weixin.qq.com/smartsheet/s3_ADkAPhQgAMgCNgAvRG0sAQaye98X1_a |
| **管理员** | ranqirong |

### 重庆战区数据汇报
| 属性 | 值 |
|------|-----|
| **表名称** | 重庆战区数据汇报 |
| **docid** | dcnIEJdDCRApHF-em4kawseUHh5aJ-IKAYQX8BV3VZRmuczVwpILf1ZzEyfasjhIDroWb9mt3aeHrjBwOkLaysRQ |
| **链接** | https://doc.weixin.qq.com/smartsheet/s3_ADkAPhQgAMgCNnUbQnzEdTTqVvjft_a |
| **子表** | 数据汇报 (sheet_id: q979lj) |
| **字段数** | 27 |
| **视图** | 数据填报表单 (VIEW_TYPE_FORM, view_id: vRUiTY) |
| **管理员** | ranqirong, wangdongmei, mozhangjun |

---

## 九、常见错误码

| errcode | errmsg | 原因 | 解决方案 |
|---------|--------|------|---------|
| 640054 | invalid param | doc_type 不支持 | 智能表格用 doc_type=10 |
| 640008 | permision deny | 没有权限管理文档成员 | 必须用优居数据应用创建 |
| 2022017 | Smartsheet invalid number field | 数字字段缺少 property_number | 添加 property_number |
| 2022018 | Smartsheet invalid datetime field | 日期时间字段格式错误 | 检查字段定义 |
| 2022010 | Smartsheet invalid field type | 字段类型枚举值错误 | 使用正确的 FIELD_TYPE_XXX |
| 2640008 | Operation failed | 操作失败 | 检查参数是否正确 |

---

## 十、注意事项总结

1. **创建文档必须用 doc_type=10**（智能表格），不是 4（普通表格）
2. **创建后必须添加 ranqirong 为管理员**（auth=7）
3. **默认子表有5个字段**，需要先处理再添加
4. **数字字段必须带 property_number**，否则报错 2022017
5. **add_records 有bug**，需要用 update_records 写入数据
6. **添加字段建议分批**，每批10个
7. **视图类型支持 FORM**（表单视图），虽然文档未列出但API可用
8. **update_fields 不能改类型**，只能改名，field_type 必须传原始类型
9. **values 的 key 必须是字段标题（field_title）**，不能用 field_id
10. **文本字段的 values 格式**必须是 `[{"type": "text", "text": "内容"}]`
11. **⚠️ 重名用户：王冬梅**
    - 正确 userid: `wangdongmei`（部门281）✅
    - 错误 userid: `19117501754`（部门5067）❌ 禁止使用
    - 任何场景涉及「王冬梅」必须使用 `wangdongmei`
