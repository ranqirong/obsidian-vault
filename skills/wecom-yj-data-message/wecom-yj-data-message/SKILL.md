---
name: wecom-yj-data-message
description: 通过企业微信"优居数据"应用号发送消息给指定用户。当用户需要通过企微应用推送通知、告警、测试消息或数据提醒时使用此skill。触发词包括"通过优居数据发消息"、"企微应用消息"、"企业微信应用号发送"等。
agent_created: true
---

# 企业微信优居数据应用消息发送

## 概述

此skill用于通过企业微信"优居数据"应用号（AgentId: 1000072）向指定用户发送消息。适用于推送通知、告警提醒、测试消息、数据报告等场景。

## 应用凭证

| 参数 | 值 |
|------|-----|
| CorpID | `ww08599edfddb8a7f7` |
| AgentId | `1000072` |
| Secret | `9JC0zgRmhlZdtLR3cotpfilHEKTOeJ-mliH-SC-nlo8` |

## 使用方法

### 1. 获取 Access Token

```bash
ACCESS_TOKEN=$(curl -s "https://qyapi.weixin.qq.com/cgi-bin/gettoken?corpid=ww08599edfddb8a7f7&corpsecret=9JC0zgRmhlZdtLR3cotpfilHEKTOeJ-mliH-SC-nlo8" | python3 -c "import sys,json; print(json.load(sys.stdin)['access_token'])")
```

### 2. 发送文本消息

```bash
curl -s -X POST "https://qyapi.weixin.qq.com/cgi-bin/message/send?access_token=$ACCESS_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "touser": "<用户ID>",
    "msgtype": "text",
    "agentid": 1000072,
    "text": {
      "content": "<消息内容>"
    },
    "safe": 0
  }'
```

### 3. 发送 Markdown 消息

```bash
curl -s -X POST "https://qyapi.weixin.qq.com/cgi-bin/message/send?access_token=$ACCESS_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "touser": "<用户ID>",
    "msgtype": "markdown",
    "agentid": 1000072,
    "markdown": {
      "content": "<Markdown内容>"
    },
    "safe": 0
  }'
```

### 4. 发送卡片消息

```bash
curl -s -X POST "https://qyapi.weixin.qq.com/cgi-bin/message/send?access_token=$ACCESS_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "touser": "<用户ID>",
    "msgtype": "textcard",
    "agentid": 1000072,
    "textcard": {
      "title": "<卡片标题>",
      "description": "<卡片描述>",
      "url": "<跳转链接>",
      "btntxt": "详情"
    },
    "safe": 0
  }'
```

## 参数说明

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| touser | string | 是 | 接收用户ID，多个用 `\|` 分隔，如 `user1\|user2` |
| toparty | string | 否 | 接收部门ID，多个用 `\|` 分隔 |
| totag | string | 否 | 接收标签ID，多个用 `\|` 分隔 |
| msgtype | string | 是 | 消息类型：text/markdown/textcard等 |
| agentid | int | 是 | 应用ID：1000072 |
| safe | int | 否 | 是否保密消息：0否，1是 |

## 常用用户ID

| 姓名 | 用户ID |
|------|--------|
| 冉启荣 | `ranqirong` |
| 李柏晓 | `liboxiao` |

## 返回值

成功响应：
```json
{
  "errcode": 0,
  "errmsg": "ok",
  "msgid": "xxx"
}
```

失败响应：
```json
{
  "errcode": <错误码>,
  "errmsg": "<错误信息>"
}
```

## IP白名单

调用API的机器IP必须在企业微信后台配置白名单，否则返回 `errcode: 60020, errmsg: "not allow to access from your ip"`。

**已配置IP列表**（企微管理后台 → 应用管理 → 优居数据 → 企业可信IP）：
```
113.14.239.183;134.175.128.94;175.27.167.245;220.197.21.35;
43.250.245.140;58.59.212.121;58.59.212.246;58.59.213.147;
58.59.213.223;58.59.216.119;58.59.216.200;58.59.217.9;
58.59.221.248;58.59.221.7
```

**排错步骤**：
1. 收到 `errcode 60020` → 当前机器IP未在白名单
2. 执行 `curl ifconfig.me` 获取本机公网IP
3. 在企微管理后台添加该IP到可信IP列表
4. 重试发送

## 注意事项

1. Token 有效期为 7200 秒，建议缓存复用
2. 每个应用每天的发送量有配额限制
3. 用户必须在企业微信中关注了该应用才能收到消息
4. 保密消息（safe=1）会在客户端显示"机密消息"提示
5. **Secret必须使用本skill中的凭证**，不要使用其他应用的Secret（如会话存档应用的Secret），否则会返回权限错误
6. 发送成功后会返回 `msgid`，可用于消息追踪

## 脚本工具

可使用 `scripts/send_message.py` 脚本快速发送消息：

```bash
python3 ~/.workbuddy/skills/wecom-yj-data-message/scripts/send_message.py --user ranqirong --msg "测试消息"
```
