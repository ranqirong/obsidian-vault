# 企业微信智能表格创建 Skill

> 使用指定企业微信应用，通过原生 HTTP API 创建、配置和写入智能表格。
> 适用于所有需要创建智能表格、配置字段、写入数据的场景。

---

## 应用配置

| 参数 | 值 |
|------|-----|
| **CorpID** | `ww08599edfddb8a7f7` |
| **CorpSecret** | `D0hMJ6-C9wV-pp2mlkUisMKKGPCybaigOSz1iBmHcn4` |
| **AgentId** | `1000071` |
| **Base URL** | `https://qyapi.weixin.qq.com` |

⚠️ **禁止**使用 `wecom_mcp` 工具操作智能表格，**必须**使用原生 HTTP API。

---

## 完整创建流程

```
步骤1: 获取 access_token
  → GET /cgi-bin/gettoken

步骤2: 创建智能表格 (doc_type=10)
  → POST /cgi-bin/wedoc/create_doc
  → 返回 docid + url

步骤3: 添加 ranqirong 为管理员
  → POST /cgi-bin/wedoc/mod_doc_member
  → auth=7（管理员权限）

步骤4: 获取默认子表
  → POST /cgi-bin/wedoc/smartsheet/get_sheet
  → 返回 sheet_id

步骤5: 获取默认字段列表
  → POST /cgi-bin/wedoc/smartsheet/get_fields
  → 返回5个默认字段

步骤6: 处理默认字段
  → update_fields: 重命名需要的字段
  → delete_fields: 删除不需要的字段

步骤7: 添加自定义字段
  → POST /cgi-bin/wedoc/smartsheet/add_fields
  → ⚠️ 数字字段必须带 property_number

步骤8: 添加空记录 + 更新数据
  → add_records: 创建空记录
  → update_records: 真正写入数据

步骤9: 创建视图（可选）
  → POST /cgi-bin/wedoc/smartsheet/add_view
```

---

## Python 核心库

```python
#!/usr/bin/env python3
"""企业微信智能表格创建核心库"""

import urllib.request
import json
import time

# === 应用配置 ===
CORP_ID = "ww08599edfddb8a7f7"
CORP_SECRET = "D0hMJ6-C9wV-pp2mlkUisMKKGPCybaigOSz1iBmHcn4"
ADMIN_USERID = "ranqirong"
BASE = "https://qyapi.weixin.qq.com/cgi-bin"


def get_token():
    """获取 access_token"""
    url = f"{BASE}/gettoken?corpid={CORP_ID}&corpsecret={CORP_SECRET}"
    with urllib.request.urlopen(url) as resp:
        data = json.loads(resp.read())
    if data.get("errcode") != 0:
        raise Exception(f"获取token失败: {data}")
    return data["access_token"]


def api_post(path, payload, token=None):
    """发送 POST 请求到企业微信 API"""
    sep = "&" if "?" in path else "?"
    url = f"{BASE}{path}{sep}access_token={token}" if token else f"{BASE}{path}"
    data = json.dumps(payload, ensure_ascii=False).encode()
    req = urllib.request.Request(url, data=data, headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req) as resp:
        return json.loads(resp.read())


def create_smartsheet(doc_name, token):
    """
    创建智能表格

    Args:
        doc_name: 表格名称
        token: access_token

    Returns:
        dict: {"docid": "...", "url": "..."}
    """
    r = api_post("/wedoc/create_doc", {
        "doc_type": 10,
        "doc_name": doc_name
    }, token)
    if r.get("errcode") != 0:
        raise Exception(f"创建表格失败: {r}")
    return {"docid": r["docid"], "url": r.get("url", "")}


def add_admin(docid, userid, token):
    """添加文档管理员"""
    return api_post("/wedoc/mod_doc_member", {
        "docid": docid,
        "update_file_member_list": [{"type": 1, "auth": 7, "userid": userid}]
    }, token)


def get_sheet(docid, token):
    """获取默认子表"""
    r = api_post("/wedoc/smartsheet/get_sheet", {"docid": docid}, token)
    if r.get("errcode") != 0:
        raise Exception(f"获取子表失败: {r}")
    return r["sheet_list"][0]


def get_fields(docid, sheet_id, token):
    """获取字段列表"""
    r = api_post("/wedoc/smartsheet/get_fields", {
        "docid": docid, "sheet_id": sheet_id
    }, token)
    if r.get("errcode") != 0:
        raise Exception(f"获取字段失败: {r}")
    return r["fields"]


def update_fields(docid, sheet_id, fields, token):
    """重命名/更新字段"""
    return api_post("/wedoc/smartsheet/update_fields", {
        "docid": docid, "sheet_id": sheet_id, "fields": fields
    }, token)


def delete_fields(docid, sheet_id, field_ids, token):
    """删除字段"""
    return api_post("/wedoc/smartsheet/delete_fields", {
        "docid": docid, "sheet_id": sheet_id, "field_ids": field_ids
    }, token)


def add_fields(docid, sheet_id, fields, token):
    """添加自定义字段（建议每批≤10个）"""
    return api_post("/wedoc/smartsheet/add_fields", {
        "docid": docid, "sheet_id": sheet_id, "fields": fields
    }, token)


def add_records(docid, sheet_id, count, token):
    """
    添加空记录

    ⚠️ add_records API 有bug，添加后 values 为空
    必须配合 update_records 使用

    Args:
        count: 要创建的记录数

    Returns:
        list: record_id 列表
    """
    records = [{"fields": {}} for _ in range(count)]
    r = api_post("/wedoc/smartsheet/add_records", {
        "docid": docid,
        "sheet_id": sheet_id,
        "key_type": "CELL_VALUE_KEY_TYPE_FIELD_TITLE",
        "records": records
    }, token)
    if r.get("errcode") != 0:
        raise Exception(f"添加记录失败: {r}")
    return [rec["record_id"] for rec in r["records"]]


def update_records(docid, sheet_id, records, token):
    """
    更新记录（真正写入数据）

    Args:
        records: [{"record_id": "...", "values": {...}}]

    values 格式规则:
    - 文本: {"字段名": [{"type": "text", "text": "内容"}]}
    - 数字: {"字段名": 数字}
    - 日期: {"字段名": 毫秒时间戳}  # ⚠️ 必须用时间戳！
    - 人员: {"字段名": [{"type": "user", "userid": "xxx"}]}
    """
    return api_post("/wedoc/smartsheet/update_records", {
        "docid": docid,
        "sheet_id": sheet_id,
        "key_type": "CELL_VALUE_KEY_TYPE_FIELD_TITLE",
        "records": records
    }, token)


def get_records(docid, sheet_id, token, offset=0, limit=100):
    """获取记录"""
    return api_post("/wedoc/smartsheet/get_records", {
        "docid": docid, "sheet_id": sheet_id,
        "key_type": "CELL_VALUE_KEY_TYPE_FIELD_TITLE",
        "offset": offset, "limit": limit
    }, token)


def add_view(docid, sheet_id, view_title, view_type, token, extra=None):
    """
    创建视图

    Args:
        view_type: VIEW_TYPE_GRID | VIEW_TYPE_KANBAN | VIEW_TYPE_GALLERY |
                   VIEW_TYPE_GANTT | VIEW_TYPE_CALENDAR | VIEW_TYPE_FORM
        extra: 甘特图/日历视图需要的额外参数
    """
    payload = {
        "docid": docid,
        "sheet_id": sheet_id,
        "view_title": view_title,
        "view_type": view_type
    }
    if extra:
        payload.update(extra)
    return api_post("/wedoc/smartsheet/add_view", payload, token)


def date_to_timestamp(date_str):
    """日期字符串转毫秒时间戳（用于日期字段写入）"""
    dt = time.strptime(date_str, "%Y-%m-%d")
    return int(time.mktime(dt)) * 1000


# === 字段类型常量 ===
FIELD_TEXT = "FIELD_TYPE_TEXT"
FIELD_NUMBER = "FIELD_TYPE_NUMBER"
FIELD_DATE = "FIELD_TYPE_DATE_TIME"
FIELD_SINGLE_SELECT = "FIELD_TYPE_SINGLE_SELECT"
FIELD_SELECT = "FIELD_TYPE_SELECT"
FIELD_USER = "FIELD_TYPE_USER"
FIELD_CHECKBOX = "FIELD_TYPE_CHECKBOX"
FIELD_URL = "FIELD_TYPE_URL"
FIELD_PROGRESS = "FIELD_TYPE_PROGRESS"
FIELD_PERCENTAGE = "FIELD_TYPE_PERCENTAGE"
FIELD_CURRENCY = "FIELD_TYPE_CURRENCY"
FIELD_PHONE = "FIELD_TYPE_PHONE_NUMBER"
FIELD_EMAIL = "FIELD_TYPE_EMAIL"
FIELD_IMAGE = "FIELD_TYPE_IMAGE"
FIELD_ATTACHMENT = "FIELD_TYPE_ATTACHMENT"
FIELD_LOCATION = "FIELD_TYPE_LOCATION"
```

---

## 使用示例

### 示例1: 创建项目管理系统

```python
from smartsheet_creator import *

def main():
    token = get_token()

    # 1. 创建表格
    result = create_smartsheet(token=token, doc_name="项目管理表")
    docid = result["docid"]
    print(f"✅ 表格创建成功: {result['url']}")

    # 2. 添加管理员
    add_admin(docid, "ranqirong", token)
    print("✅ 管理员已添加")

    # 3. 获取子表和默认字段
    sheet = get_sheet(docid, token)
    sheet_id = sheet["sheet_id"]
    fields = get_fields(docid, sheet_id, token)
    field_map = {f["field_title"]: f for f in fields}
    print(f"📋 默认字段: {list(field_map.keys())}")

    # 4. 重命名需要的默认字段
    update_fields(docid, sheet_id, token=token, fields=[
        {"field_id": field_map["文本"]["field_id"],
         "field_title": "项目名称", "field_type": FIELD_TEXT},
        {"field_id": field_map["数字"]["field_id"],
         "field_title": "进度", "field_type": FIELD_NUMBER,
         "property_number": {"decimal_places": 0}},
        {"field_id": field_map["日期"]["field_id"],
         "field_title": "截止日期", "field_type": FIELD_DATE},
    ])

    # 5. 删除不需要的默认字段
    to_delete = [field_map[name]["field_id"] for name in ["单选", "人员"] if name in field_map]
    if to_delete:
        delete_fields(docid, sheet_id, to_delete, token)

    # 6. 添加自定义字段
    add_fields(docid, sheet_id, token=token, fields=[
        {"field_title": "负责人", "field_type": FIELD_USER},
    ])
    # ⚠️ SINGLE_SELECT 字段在创建时可能报错 2022020
    # 可先在界面上手动添加选项，或通过其他方式处理

    # 7. 添加测试数据
    record_ids = add_records(docid, sheet_id, 3, token)
    update_records(docid, sheet_id, token=token, records=[
        {"record_id": record_ids[0], "values": {
            "项目名称": [{"type": "text", "text": "官网改版"}],
            "进度": 50,
            "截止日期": date_to_timestamp("2026-07-01"),
        }},
        {"record_id": record_ids[1], "values": {
            "项目名称": [{"type": "text", "text": "数据中台"}],
            "进度": 0,
            "截止日期": date_to_timestamp("2026-08-15"),
        }},
        {"record_id": record_ids[2], "values": {
            "项目名称": [{"type": "text", "text": "CRM系统"}],
            "进度": 100,
            "截止日期": date_to_timestamp("2026-06-30"),
        }},
    ])

    # 8. 创建表单视图
    add_view(docid, sheet_id, "数据填报", "VIEW_TYPE_FORM", token)

    print(f"🎉 完成！表格链接: {result['url']}")

if __name__ == "__main__":
    main()
```

---

## ⚠️ 已知问题与解决方案

| 问题 | 错误码 | 解决方案 |
|------|--------|---------|
| 单选字段创建失败 | 2022020 | 暂时无法通过 API 创建带选项的单选字段，建议在界面上手动添加选项 |
| add_records values 为空 | — | 必须用 update_records 二次写入 |
| 日期字段写入失败 | 2022034 | ⚠️ 必须用**毫秒时间戳**，不能用日期字符串 |
| 数字字段创建失败 | 2022017 | 必须带 `property_number` 参数 |

---

## 记录 values 格式速查表

| 字段类型 | values 格式 | 示例 |
|---------|------------|------|
| 文本 | `[{"type": "text", "text": "..."}]` | `[{"type": "text", "text": "测试"}]` |
| 数字 | 直接传数字 | `50` |
| 日期 | **毫秒时间戳** | `1782835200000` |
| 人员 | `[{"type": "user", "userid": "..."}]` | `[{"type": "user", "userid": "ranqirong"}]` |

---

## 完整 API 接口

| 操作 | API 路径 | 方法 |
|------|---------|------|
| 获取token | `/cgi-bin/gettoken` | GET |
| 创建文档 | `/cgi-bin/wedoc/create_doc` | POST |
| 修改成员权限 | `/cgi-bin/wedoc/mod_doc_member` | POST |
| 获取子表 | `/cgi-bin/wedoc/smartsheet/get_sheet` | POST |
| 获取字段 | `/cgi-bin/wedoc/smartsheet/get_fields` | POST |
| 添加字段 | `/cgi-bin/wedoc/smartsheet/add_fields` | POST |
| 更新字段 | `/cgi-bin/wedoc/smartsheet/update_fields` | POST |
| 删除字段 | `/cgi-bin/wedoc/smartsheet/delete_fields` | POST |
| 获取记录 | `/cgi-bin/wedoc/smartsheet/get_records` | POST |
| 添加记录 | `/cgi-bin/wedoc/smartsheet/add_records` | POST |
| 更新记录 | `/cgi-bin/wedoc/smartsheet/update_records` | POST |
| 添加视图 | `/cgi-bin/wedoc/smartsheet/add_view` | POST |
