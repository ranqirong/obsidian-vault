# 企业微信智能表格 (wedoc-smartsheet)

操作企业微信智能表格的完整技能，支持创建表格、添加字段、添加记录、查询数据等功能。

## 使用场景

- "创建智能表格"
- "查看智能表格数据"
- "给智能表格添加记录"
- "查询智能表格的字段"

## 凭证

- CorpID: `ww08599edfddb8a7f7`
- CorpSecret: `au8nzXUAK35ju7pSwnoLDWWo4VV5bdME369re-yJD6I`

## API 端点

| 功能 | 方法 | URL |
|------|------|-----|
| 获取access_token | GET | `https://qyapi.weixin.qq.com/cgi-bin/gettoken` |
| 创建文档 | POST | `https://qyapi.weixin.qq.com/cgi-bin/wedoc/create_doc` |
| 添加子表 | POST | `https://qyapi.weixin.qq.com/cgi-bin/wedoc/smartsheet/add_sheet` |
| 查询子表 | POST | `https://qyapi.weixin.qq.com/cgi-bin/wedoc/smartsheet/get_sheets` |
| 添加字段 | POST | `https://qyapi.weixin.qq.com/cgi-bin/wedoc/smartsheet/add_fields` |
| 查询字段 | POST | `https://qyapi.weixin.qq.com/cgi-bin/wedoc/smartsheet/get_fields` |
| 添加记录 | POST | `https://qyapi.weixin.qq.com/cgi-bin/wedoc/smartsheet/add_records` |
| 查询记录 | POST | `https://qyapi.weixin.qq.com/cgi-bin/wedoc/smartsheet/get_records` |

## 创建智能表格

### 步骤1: 创建文档 (doc_type=10 为智能表格)

```
POST /cgi-bin/wedoc/create_doc
Body: {
  "doc_type": 10,
  "doc_name": "表格名称"
}
```

### 步骤2: 添加子表

```
POST /cgi-bin/wedoc/smartsheet/add_sheet
Body: {
  "docid": "DOC_ID",
  "properties": {
    "title": "子表名称"
  }
}
```

### 步骤3: 添加字段

```
POST /cgi-bin/wedoc/smartsheet/add_fields
Body: {
  "docid": "DOC_ID",
  "sheet_id": "SHEET_ID",
  "fields": [
    {
      "field_title": "城市公司",
      "field_type": "FIELD_TYPE_TEXT"
    },
    {
      "field_title": "本月收房",
      "field_type": "FIELD_TYPE_TEXT"
    }
  ]
}
```

## field_type 字段类型

| 值 | 类型 |
|----|------|
| `FIELD_TYPE_TEXT` | 文本 |
| `FIELD_TYPE_NUMBER` | 数字 |
| `FIELD_TYPE_SINGLE_SELECT` | 单选 |
| `FIELD_TYPE_MULTI_SELECT` | 多选 |
| `FIELD_TYPE_DATE_TIME` | 日期 |
| `FIELD_TYPE_USER` | 成员 |
| `FIELD_TYPE_CHECKBOX` | 复选框 |
| `FIELD_TYPE_CURRENCY` | 货币 |
| `FIELD_TYPE_PERCENTAGE` | 百分数 |

## 添加记录

```
POST /cgi-bin/wedoc/smartsheet/add_records
Body: {
  "docid": "DOC_ID",
  "sheet_id": "SHEET_ID",
  "records": [
    {
      "fields": {
        "城市公司": {"text": "南宁", "type": "text"},
        "本月收房": {"text": "10", "type": "text"}
      }
    }
  ]
}
```

## 查询记录

```
POST /cgi-bin/wedoc/smartsheet/get_records
Body: {
  "docid": "DOC_ID",
  "sheet_id": "SHEET_ID",
  "key_type": "CELL_VALUE_KEY_TYPE_FIELD_TITLE",
  "limit": 100
}
```

## 已测试的智能表格

- **优卖数据表-API创建**
  - docid: `dcqH0sTexM4XmjiGJ-qbl-2hH8bDBrxKD0KjR3ADr-UWvX_TBELF4AUlkRqGKCgs2eIcuej-9nUySgKYZi1cXpCg`
  - sheet_id: `q979lj`
  - 字段: 文本, 本月创收, 存量房源, 数字, 人员, 本月收房, 日期, 本月出房, 单选, 城市公司

## 使用方式

告诉AI要做什么（创建、查询、添加记录），以及表格的docid和sheet_id。

## 参考文档

- 新建文档: https://developer.work.weixin.qq.com/document/path/97460
- 添加子表: https://developer.work.weixin.qq.com/document/path/99896
- 添加字段: https://developer.work.weixin.qq.com/document/path/99904
- 查询字段: https://developer.work.weixin.qq.com/document/path/101157
- 添加记录: https://developer.work.weixin.qq.com/document/path/99907
- 查询记录: https://developer.work.weixin.qq.com/document/path/101158
