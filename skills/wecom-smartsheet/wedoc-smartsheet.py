#!/usr/bin/env python3
"""
企业微信智能表格管理脚本
支持：创建表格、添加字段、添加记录、查询数据

用法:
    # 创建智能表格
    python wedoc-smartsheet.py create <name> [fields_json]

    # 查询表格数据
    python wedoc-smartsheet.py query <docid> <sheet_id>

    # 添加记录
    python wedoc-smartsheet.py add <docid> <sheet_id> <records_json>

示例:
    # 创建表格
    python wedoc-smartsheet.py create "销售数据" '[{"name":"城市","type":"TEXT"},{"name":"销售额","type":"TEXT"}]'

    # 查询数据
    python wedoc-smartsheet.py query dcqH0sTexM4XmjiGJ... q979lj

    # 添加记录
    python wedoc-smartsheet.py add dcqH0sTexM4XmjiGJ... q979lj '[{"城市":"南宁","销售额":"10000"}]'
"""

import requests
import json
import datetime
import sys
import os

# 企业微信凭证
CORP_ID = "ww08599edfddb8a7f7"
CORP_SECRET = "au8nzXUAK35ju7pSwnoLDWWo4VV5bdME369re-yJD6I"


def get_access_token():
    """获取 access_token"""
    url = f"https://qyapi.weixin.qq.com/cgi-bin/gettoken"
    params = {"corpid": CORP_ID, "corpsecret": CORP_SECRET}
    resp = requests.get(url, params=params).json()
    if resp.get("errcode") == 0:
        return resp["access_token"]
    raise Exception(f"获取access_token失败: {resp}")


def create_doc(access_token, doc_name, doc_type=10):
    """创建文档"""
    url = f"https://qyapi.weixin.qq.com/cgi-bin/wedoc/create_doc"
    params = {"access_token": access_token}
    data = {
        "doc_type": doc_type,  # 10 = 智能表格
        "doc_name": doc_name
    }
    resp = requests.post(url, params=params, json=data).json()
    return resp


def add_sheet(access_token, docid, sheet_name):
    """添加子表"""
    url = f"https://qyapi.weixin.qq.com/cgi-bin/wedoc/smartsheet/add_sheet"
    params = {"access_token": access_token}
    data = {
        "docid": docid,
        "properties": {"title": sheet_name}
    }
    resp = requests.post(url, params=params, json=data).json()
    return resp


def add_fields(access_token, docid, sheet_id, fields):
    """添加字段"""
    url = f"https://qyapi.weixin.qq.com/cgi-bin/wedoc/smartsheet/add_fields"
    params = {"access_token": access_token}

    # 转换字段格式
    formatted_fields = []
    field_type_map = {
        "TEXT": "FIELD_TYPE_TEXT",
        "NUMBER": "FIELD_TYPE_NUMBER",
        "SINGLE_SELECT": "FIELD_TYPE_SINGLE_SELECT",
        "MULTI_SELECT": "FIELD_TYPE_MULTI_SELECT",
        "DATE": "FIELD_TYPE_DATE_TIME",
        "USER": "FIELD_TYPE_USER",
        "CHECKBOX": "FIELD_TYPE_CHECKBOX",
        "CURRENCY": "FIELD_TYPE_CURRENCY",
        "PERCENTAGE": "FIELD_TYPE_PERCENTAGE"
    }

    for f in fields:
        field_type = field_type_map.get(f.get("type", "TEXT"), "FIELD_TYPE_TEXT")
        formatted_fields.append({
            "field_title": f["name"],
            "field_type": field_type
        })

    data = {
        "docid": docid,
        "sheet_id": sheet_id,
        "fields": formatted_fields
    }
    resp = requests.post(url, params=params, json=data).json()
    return resp


def get_fields(access_token, docid, sheet_id):
    """获取字段"""
    url = f"https://qyapi.weixin.qq.com/cgi-bin/wedoc/smartsheet/get_fields"
    params = {"access_token": access_token}
    data = {"docid": docid, "sheet_id": sheet_id}
    resp = requests.post(url, params=params, json=data).json()
    return resp


def add_records(access_token, docid, sheet_id, records):
    """添加记录"""
    url = f"https://qyapi.weixin.qq.com/cgi-bin/wedoc/smartsheet/add_records"
    params = {"access_token": access_token}

    # 转换记录格式
    formatted_records = []
    for rec in records:
        fields = {}
        for key, value in rec.items():
            if isinstance(value, str):
                fields[key] = {"text": value, "type": "text"}
            elif isinstance(value, (int, float)):
                fields[key] = value
            else:
                fields[key] = {"text": str(value), "type": "text"}
        formatted_records.append({"fields": fields})

    data = {
        "docid": docid,
        "sheet_id": sheet_id,
        "records": formatted_records
    }
    resp = requests.post(url, params=params, json=data).json()
    return resp


def get_records(access_token, docid, sheet_id):
    """获取记录"""
    url = f"https://qyapi.weixin.qq.com/cgi-bin/wedoc/smartsheet/get_records"
    params = {"access_token": access_token}
    data = {
        "docid": docid,
        "sheet_id": sheet_id,
        "key_type": "CELL_VALUE_KEY_TYPE_FIELD_TITLE",
        "limit": 100
    }
    resp = requests.post(url, params=params, json=data).json()
    return resp


def parse_value(val):
    """解析单元格值"""
    if val is None:
        return ""
    if isinstance(val, (int, float)):
        return str(val)
    if isinstance(val, str):
        return val
    if isinstance(val, list):
        if not val:
            return ""
        item = val[0]
        if isinstance(item, dict):
            if "text" in item:
                return item["text"]
            if "user_id" in item:
                return item.get("name", item["user_id"])
        return str(item)
    return str(val)


def cmd_create(name, fields_str=None):
    """创建智能表格"""
    print("=" * 60)
    print(f"📝 创建智能表格: {name}")
    print("=" * 60)

    access_token = get_access_token()
    print("✅ access_token 获取成功")

    # 1. 创建文档
    print(f"\n步骤1: 创建文档...")
    result = create_doc(access_token, name)
    if result.get("errcode") != 0:
        print(f"❌ 创建文档失败: {result.get('errmsg')}")
        return None

    docid = result.get("docid")
    url = result.get("url")
    print(f"✅ 文档创建成功!")
    print(f"   docid: {docid}")
    print(f"   url: {url}")

    # 2. 添加子表
    print(f"\n步骤2: 添加子表...")
    result = add_sheet(access_token, docid, "Sheet1")
    if result.get("errcode") != 0:
        print(f"❌ 添加子表失败: {result.get('errmsg')}")
        return {"docid": docid, "url": url, "sheet_id": None}

    sheet_id = result.get("properties", {}).get("sheet_id")
    print(f"✅ 子表创建成功!")
    print(f"   sheet_id: {sheet_id}")

    # 3. 添加字段
    if fields_str:
        print(f"\n步骤3: 添加字段...")
        fields = json.loads(fields_str)
        result = add_fields(access_token, docid, sheet_id, fields)
        if result.get("errcode") == 0:
            print(f"✅ 字段添加成功! 共 {len(result.get('fields', []))} 个字段")
        else:
            print(f"⚠️ 添加字段失败: {result.get('errmsg')}")

    print(f"\n{'='*60}")
    print(f"✅ 智能表格创建完成!")
    print(f"   docid: {docid}")
    print(f"   sheet_id: {sheet_id}")
    print(f"   url: {url}")
    print("=" * 60)

    return {"docid": docid, "sheet_id": sheet_id, "url": url}


def cmd_query(docid, sheet_id):
    """查询表格数据"""
    print("=" * 60)
    print(f"📋 查询智能表格数据")
    print("=" * 60)
    print(f"   docid: {docid[:20]}...")
    print(f"   sheet_id: {sheet_id}")

    access_token = get_access_token()
    print("✅ access_token 获取成功")

    # 获取字段
    print(f"\n📌 字段信息:")
    fields_resp = get_fields(access_token, docid, sheet_id)
    if fields_resp.get("errcode") == 0:
        fields = fields_resp.get("fields", [])
        field_titles = [f["field_title"] for f in fields]
        print(f"   共 {len(fields)} 个字段: {', '.join(field_titles)}")
    else:
        print(f"   ⚠️ 获取字段失败: {fields_resp.get('errmsg')}")
        fields = []
        field_titles = []

    # 获取记录
    print(f"\n📌 记录信息:")
    records_resp = get_records(access_token, docid, sheet_id)
    if records_resp.get("errcode") == 0:
        records = records_resp.get("records", [])
        total = records_resp.get("total", len(records))
        print(f"   共 {total} 条记录")

        # 筛选有数据的记录
        data_records = [r for r in records if r.get("values")]

        if data_records:
            print(f"\n{'─'*60}")
            for idx, rec in enumerate(data_records, 1):
                print(f"\n📝 记录 {idx}")
                create_time = int(rec.get("create_time", 0))
                update_time = int(rec.get("update_time", 0))
                if create_time:
                    print(f"   🕐 创建: {datetime.datetime.fromtimestamp(create_time/1000).strftime('%Y-%m-%d %H:%M:%S')}")
                if update_time:
                    print(f"   🕐 更新: {datetime.datetime.fromtimestamp(update_time/1000).strftime('%Y-%m-%d %H:%M:%S')}")

                values = rec.get("values", {})
                for title in field_titles:
                    val = values.get(title)
                    parsed_val = parse_value(val)
                    if parsed_val:
                        print(f"   📌 {title}: {parsed_val}")
    else:
        print(f"   ❌ 获取记录失败: {records_resp.get('errmsg')}")

    print(f"\n{'='*60}")


def cmd_add(docid, sheet_id, records_str):
    """添加记录"""
    print("=" * 60)
    print(f"📝 添加记录")
    print("=" * 60)

    access_token = get_access_token()
    print("✅ access_token 获取成功")

    records = json.loads(records_str)
    print(f"   准备添加 {len(records)} 条记录")

    result = add_records(access_token, docid, sheet_id, records)

    if result.get("errcode") == 0:
        added = result.get("records", [])
        print(f"\n✅ 添加成功! 共 {len(added)} 条记录")
    else:
        print(f"\n❌ 添加失败: {result.get('errmsg')}")


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        print("\n命令:")
        print("  create <name> [fields_json]")
        print("  query <docid> <sheet_id>")
        print("  add <docid> <sheet_id> <records_json>")
        sys.exit(1)

    cmd = sys.argv[1]

    if cmd == "create":
        if len(sys.argv) < 3:
            print("用法: python wedoc-smartsheet.py create <name> [fields_json]")
            sys.exit(1)
        name = sys.argv[2]
        fields = sys.argv[3] if len(sys.argv) > 3 else None
        cmd_create(name, fields)

    elif cmd == "query":
        if len(sys.argv) < 4:
            print("用法: python wedoc-smartsheet.py query <docid> <sheet_id>")
            sys.exit(1)
        docid = sys.argv[2]
        sheet_id = sys.argv[3]
        cmd_query(docid, sheet_id)

    elif cmd == "add":
        if len(sys.argv) < 5:
            print("用法: python wedoc-smartsheet.py add <docid> <sheet_id> <records_json>")
            sys.exit(1)
        docid = sys.argv[2]
        sheet_id = sys.argv[3]
        records = sys.argv[4]
        cmd_add(docid, sheet_id, records)

    else:
        print(f"未知命令: {cmd}")
        print("支持的命令: create, query, add")
        sys.exit(1)


if __name__ == "__main__":
    main()
