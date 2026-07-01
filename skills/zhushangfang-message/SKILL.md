---
name: zhushangfang-message
description: |
  通过企业微信「住上房」应用(AgentID: 1000078)向指定用户发送文本消息。
  当用户说"通过住上房发消息"、"用住上房应用发送"、"住上房推送消息"等时使用此技能。
  支持批量发送给多人，每条消息可以不同内容。
agent_created: true
---

# 企业微信「住上房」应用消息发送技能

## 功能概述

通过「住上房」应用向企业微信用户发送个性化文本消息。

## 应用凭证

| 参数 | 值 |
|------|-----|
| CorpID | `ww08599edfddb8a7f7` |
| AgentID | `1000078` |
| Secret | `g4n2KxrjFm5PPDyz5bHsT3bcg55LlMjBVh9kIeyh8g4` |

## 执行流程

### Step 1：获取 Access Token

在服务器上执行Python代码获取Token：

```python
import requests
CORP_ID = "ww08599edfddb8a7f7"
CORP_SECRET = "g4n2KxrjFm5PPDyz5bHsT3bcg55LlMjBVh9kIeyh8g4"
resp = requests.get(f"https://qyapi.weixin.qq.com/cgi-bin/gettoken?corpid={CORP_ID}&corpsecret={CORP_SECRET}")
token = resp.json()["access_token"]
```

### Step 2：发送消息

```python
def send_msg(user, msg):
    data = {
        "touser": user,
        "msgtype": "text",
        "agentid": 1000078,
        "text": {"content": msg},
        "safe": 0
    }
    r = requests.post(f"https://qyapi.weixin.qq.com/cgi-bin/message/send?access_token={token}", json=data)
    return r.json()
```

### Step 3：批量发送

```python
users = [
    ("userid1", "姓名1", "消息内容1"),
    ("userid2", "姓名2", "消息内容2"),
]
for userid, name, msg in users:
    result = send_msg(userid, msg)
    print(f"{name}: {result.get('errmsg')}")
```

## 执行方式

### 方式一：通过SSH在服务器执行（推荐）

使用sshpass在服务器 `175.27.167.245` 上执行Python脚本：

```bash
sshpass -p 'Yjjt888888' ssh -o StrictHostKeyChecking=no ubuntu@175.27.167.245 'python3 << "PYEOF"
import requests
# ... 发送代码 ...
PYEOF'
```

### 方式二：本地执行

确保本机IP在企业微信后台的可信IP列表中（`113.14.239.183;134.175.128.94;175.27.167.245;220.197.21.35;43.250.245.140;58.59.212.121`等）。

## 常用用户ID

| 姓名 | userid |
|------|--------|
| 冉启荣 | `ranqirong` |
| 曾丽 | `ZengLi` |
| 成静 | `chengjing` |
| 庞莹莹 | `pangyingying` |
| 廖彬坚 | `liaobinjian` |
| 王冬梅 | `wangdongmei` |
| 张芃芃 | `zhangpengpeng` |

## 返回值

成功：`{'errcode': 0, 'errmsg': 'ok', 'msgid': 'xxx'}`

失败常见错误码：
- `60020`：IP不在可信列表
- `40014`：无效的Token
- `40003`：无效的用户ID

## 注意事项

1. Token有效期7200秒，避免频繁获取
2. 用户必须关注了「住上房」应用才能收到消息
3. 消息内容使用 `\n` 换行
4. 支持发送表情符号（emoji）

## 快捷命令

发送简单消息：
```bash
sshpass -p 'Yjjt888888' ssh ubuntu@175.27.167.245 'python3 -c "
import requests
token = requests.get(\"https://qyapi.weixin.qq.com/cgi-bin/gettoken?corpid=ww08599edfddb8a7f7&corpsecret=g4n2KxrjFm5PPDyz5bHsT3bcg55LlMjBVh9kIeyh8g4\").json()[\"access_token\"]
requests.post(f\"https://qyapi.weixin.qq.com/cgi-bin/message/send?access_token={token}\", json={\"touser\":\"USERID\",\"msgtype\":\"text\",\"agentid\":1000078,\"text\":{\"content\":\"消息内容\"},\"safe\":0}).json()
"'
```
