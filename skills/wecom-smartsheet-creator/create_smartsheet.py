#!/usr/bin/env python3
"""
企业微信智能表格创建工具
用法: python3 create_smartsheet.py "表格名称"
"""

import urllib.request
import json
import time
import sys

# === 应用配置 ===
CORP_ID = "ww08599edfddb8a7f7"
CORP_SECRET = "D0hMJ6-C9wV-pp2mlkUisMKKGPCybaigOSz1iBmHcn4"
ADMIN_USERID = "ranqirong"
BASE = "https://qyapi.weixin.qq.com/cgi-bin"


def get_token():
    url = f"{BASE}/gettoken?corpid={CORP_ID}&corpsecret={CORP_SECRET}"
    with urllib.request.urlopen(url) as resp:
        data = json.loads(resp.read())
    if data.get("errcode") != 0:
        raise Exception(f"获取token失败: {data}")
    return data["access_token"]


def api_post(path, payload, token):
    sep = "&" if "?" in path else "?"
    url = f"{BASE}{path}{sep}access_token={token}"
    data = json.dumps(payload, ensure_ascii=False).encode()
    req = urllib.request.Request(url, data=data, headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req) as resp:
        return json.loads(resp.read())


def date_to_timestamp(date_str):
    dt = time.strptime(date_str, "%Y-%m-%d")
    return int(time.mktime(dt)) * 1000


def create_smartsheet(doc_name, fields_config=None, sample_data=None, add_form_view=True):
    """
    创建智能表格

    Args:
        doc_name: 表格名称
        fields_config: 字段配置列表，格式:
            [{"title": "字段名", "type": "FIELD_TYPE_XXX", "property": {...}}]
        sample_data: 示例数据列表，格式:
            [{"字段名": "值", ...}]
        add_form_view: 是否创建表单视图
    """
    token = get_token()
    print(f"🔑 Token 获取成功")

    # 1. 创建智能表格
    print(f"\n📋 步骤1: 创建智能表格「{doc_name}」")
    r = api_post("/wedoc/create_doc", {"doc_type": 10, "doc_name": doc_name}, token)
    if r.get("errcode") != 0:
        raise Exception(f"创建失败: {r}")
    docid = r["docid"]
    doc_url = r.get("url", "")
    print(f"   ✅ docid: {docid}")
    print(f"   🔗 URL: {doc_url}")

    # 2. 添加管理员
    print(f"\n👤 步骤2: 添加管理员 {ADMIN_USERID}")
    r = api_post("/wedoc/mod_doc_member", {
        "docid": docid,
        "update_file_member_list": [{"type": 1, "auth": 7, "userid": ADMIN_USERID}]
    }, token)
    print(f"   ✅ {r}")

    # 3. 获取默认子表
    print(f"\n📊 步骤3: 获取默认子表")
    r = api_post("/wedoc/smartsheet/get_sheet", {"docid": docid}, token)
    sheet_id = r["sheet_list"][0]["sheet_id"]
    sheet_title = r["sheet_list"][0]["title"]
    print(f"   ✅ sheet_id: {sheet_id} ({sheet_title})")

    # 4. 获取默认字段
    print(f"\n📝 步骤4: 获取默认字段")
    r = api_post("/wedoc/smartsheet/get_fields", {"docid": docid, "sheet_id": sheet_id}, token)
    default_fields = r["fields"]
    field_map = {f["field_title"]: f for f in default_fields}
    for f in default_fields:
        print(f"   📌 {f['field_title']} ({f['field_id']}) - {f['field_type']}")

    # 5. 处理默认字段 + 添加自定义字段
    if fields_config:
        print(f"\n🔧 步骤5: 配置字段")

        # 找出需要保留的默认字段类型
        keep_types = set()
        for fc in fields_config:
            if fc.get("from_default"):
                keep_types.add(fc["type"])

        # 重命名需要的默认字段
        rename_updates = []
        for fc in fields_config:
            if fc.get("from_default") and fc.get("default_title") in field_map:
                default_field = field_map[fc["default_title"]]
                update = {
                    "field_id": default_field["field_id"],
                    "field_title": fc["title"],
                    "field_type": fc["type"]
                }
                if "property" in fc:
                    update.update(fc["property"])
                rename_updates.append(update)

        if rename_updates:
            r = api_post("/wedoc/smartsheet/update_fields", {
                "docid": docid, "sheet_id": sheet_id, "fields": rename_updates
            }, token)
            print(f"   ✅ 重命名 {len(rename_updates)} 个字段: {r}")

        # 删除不需要的默认字段
        to_delete = []
        for f in default_fields:
            if f["field_type"] not in keep_types:
                to_delete.append(f["field_id"])
        if to_delete:
            r = api_post("/wedoc/smartsheet/delete_fields", {
                "docid": docid, "sheet_id": sheet_id, "field_ids": to_delete
            }, token)
            print(f"   ✅ 删除 {len(to_delete)} 个默认字段")

        # 添加自定义字段（分批，每批10个）
        custom_fields = [fc for fc in fields_config if not fc.get("from_default")]
        for i in range(0, len(custom_fields), 10):
            batch = custom_fields[i:i+10]
            field_defs = []
            for fc in batch:
                fd = {"field_title": fc["title"], "field_type": fc["type"]}
                if "property" in fc:
                    fd.update(fc["property"])
                field_defs.append(fd)

            r = api_post("/wedoc/smartsheet/add_fields", {
                "docid": docid, "sheet_id": sheet_id, "fields": field_defs
            }, token)
            if r.get("errcode") == 0:
                print(f"   ✅ 添加 {len(batch)} 个自定义字段")
            else:
                print(f"   ⚠️ 添加字段部分失败: {r}")

    # 6. 写入示例数据
    if sample_data:
        print(f"\n📦 步骤6: 写入 {len(sample_data)} 条示例数据")

        record_ids = []
        for i in range(0, len(sample_data), 50):
            batch_count = min(50, len(sample_data) - i)
            records = [{"fields": {}} for _ in range(batch_count)]
            r = api_post("/wedoc/smartsheet/add_records", {
                "docid": docid, "sheet_id": sheet_id,
                "key_type": "CELL_VALUE_KEY_TYPE_FIELD_TITLE",
                "records": records
            }, token)
            record_ids.extend([rec["record_id"] for rec in r["records"]])

        print(f"   📝 创建了 {len(record_ids)} 条空记录")

        # 更新记录数据
        update_batch = []
        for idx, data in enumerate(sample_data):
            if idx >= len(record_ids):
                break
            values = {}
            for key, val in data.items():
                if isinstance(val, str) and val.startswith("DATE:"):
                    values[key] = date_to_timestamp(val[5:])
                elif isinstance(val, (int, float)):
                    values[key] = val
                elif isinstance(val, dict) and val.get("type") == "user":
                    values[key] = [{"type": "user", "userid": val["userid"]}]
                else:
                    values[key] = [{"type": "text", "text": str(val)}]
            update_batch.append({"record_id": record_ids[idx], "values": values})

            # 分批更新，每批20条
            if len(update_batch) >= 20:
                r = api_post("/wedoc/smartsheet/update_records", {
                    "docid": docid, "sheet_id": sheet_id,
                    "key_type": "CELL_VALUE_KEY_TYPE_FIELD_TITLE",
                    "records": update_batch
                }, token)
                update_batch = []

        if update_batch:
            r = api_post("/wedoc/smartsheet/update_records", {
                "docid": docid, "sheet_id": sheet_id,
                "key_type": "CELL_VALUE_KEY_TYPE_FIELD_TITLE",
                "records": update_batch
            }, token)

        print(f"   ✅ 数据写入完成")

    # 7. 创建表单视图
    if add_form_view:
        print(f"\n📋 步骤7: 创建表单视图")
        r = api_post("/wedoc/smartsheet/add_view", {
            "docid": docid, "sheet_id": sheet_id,
            "view_title": "数据填报表单",
            "view_type": "VIEW_TYPE_FORM"
        }, token)
        if r.get("errcode") == 0:
            print(f"   ✅ 表单视图创建成功: {r['view']['view_id']}")
        else:
            print(f"   ⚠️ 表单视图创建失败: {r}")

    print(f"\n{'='*60}")
    print(f"🎉 智能表格创建完成！")
    print(f"📋 名称: {doc_name}")
    print(f"🔗 链接: {doc_url}")
    print(f"📝 docid: {docid}")
    print(f"{'='*60}")

    return {"docid": docid, "url": doc_url, "sheet_id": sheet_id}


if __name__ == "__main__":
    doc_name = sys.argv[1] if len(sys.argv) > 1 else "测试智能表格"
    create_smartsheet(doc_name)
