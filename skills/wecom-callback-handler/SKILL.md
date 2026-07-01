---
name: wecom-callback-handler
description: |
  处理企业微信应用回调消息的技能。用于接收、解密、处理企业微信推送的各类消息和事件。
  触发词：企微回调、企业微信回调、回调处理、消息回调、企微消息处理。
  支持的消息类型：文本、图片、语音、视频、位置、链接、事件通知等。
---

# 企业微信回调处理技能

## 功能概述

处理企业微信应用推送的回调消息，包括：
- 接收并验证消息签名
- 解密消息内容
- 根据消息类型分发处理
- 自动回复或触发后续动作

## 企业微信应用配置

### 应用参数

| 应用 | AgentID | Token | EncodingAESKey | Secret |
|------|---------|-------|----------------|--------|
| 优居数据 | `1000072` | `qzPozT3SVRN1f2O` | `eX5JtR1vg2kHJy9tdp2IYJIp3pUOyU7NLJ3AgnYH6yT` | `9JC0zgRmhlZdtLR3cotpfilHEKTOeJ-mliH-SC-nlo8` |
| 业务策略 | `1000005` | `CC2uRGui` | `E5JEkOLCuG9jChCHqisztmtjgAgPgmeTA2RHabPbcW7` | - |
| 住上房 | `1000078` | `29aBSDc81qaFplaq3t3o` | `AhnczSuefytmqmkDi3fKji0knkqpWia9qXJFpI1svym` | `g4n2KxrjFm5PPDyz5bHsT3bcg55LlMjBVh9kIeyh8g4` |

### CorpID

`ww08599edfddb8a7f7`

## 回调URL配置

| 应用 | 回调URL |
|------|---------|
| 优居数据 | `https://data.yjyz.com/data` |
| 业务策略 | `https://lexiang.yjyz.com/callback` |
| 住上房 | `https://data.yjyz.com/zhushangfang` |

## 消息处理流程

### Step 1：接收回调请求

企业微信通过POST请求推送消息到回调URL，URL参数包括：
- `msg_signature`：消息签名
- `timestamp`：时间戳
- `nonce`：随机数

### Step 2：验证签名

```python
import hashlib

def verify_signature(token, signature, timestamp, nonce):
    """验证消息签名"""
    items = [token, timestamp, nonce]
    items.sort()
    sha1 = hashlib.sha1(''.join(items).encode()).hexdigest()
    return sha1 == signature
```

### Step 3：解密消息

使用EncodingAESKey（需要Base64解码）进行AES-256-CBC解密：

```python
from Crypto.Cipher import AES
import base64

def decrypt_message(encoding_aes_key, encrypt_msg):
    """解密企业微信消息"""
    key = base64.b64decode(encoding_aes_key + '=')
    cipher = AES.new(key, AES.MODE_CBC, key[:16])
    decrypted = cipher.decrypt(base64.b64decode(encrypt_msg))
    # 去除PKCS7填充
    pad = decrypted[-1]
    return decrypted[:-pad].decode('utf-8')
```

### Step 4：解析XML消息

```python
import xml.etree.ElementTree as ET

def parse_message(xml_content):
    """解析XML格式消息"""
    root = ET.fromstring(xml_content)
    return {
        'ToUserName': root.find('ToUserName').text,
        'FromUserName': root.find('FromUserName').text,
        'CreateTime': root.find('CreateTime').text,
        'MsgType': root.find('MsgType').text,
        'Content': root.find('Content').text if root.find('Content') is not None else None,
        'MsgId': root.find('MsgId').text if root.find('MsgId') is not None else None,
        'AgentID': root.find('AgentID').text if root.find('AgentID') is not None else None,
    }
```

### Step 5：处理消息

根据MsgType分发处理：

| MsgType | 说明 | 处理建议 |
|---------|------|---------|
| `text` | 文本消息 | 解析指令，执行对应操作 |
| `image` | 图片消息 | 下载图片，OCR识别或存储 |
| `voice` | 语音消息 | 转文字处理 |
| `video` | 视频消息 | 存储或转发 |
| `location` | 位置消息 | 提取经纬度信息 |
| `link` | 链接消息 | 提取标题和URL |
| `event` | 事件消息 | 处理关注/取消关注等事件 |

### Step 6：响应消息

```python
def build_response(to_user, from_user, content):
    """构建回复消息XML"""
    import time
    return f'''<xml>
<ToUserName><![CDATA[{to_user}]]></ToUserName>
<FromUserName><![CDATA[{from_user}]]></FromUserName>
<CreateTime>{int(time.time())}</CreateTime>
<MsgType><![CDATA[text]]></MsgType>
<Content><![CDATA[{content}]]></Content>
</xml>'''
```

## 常见事件类型

| Event | 说明 | 处理建议 |
|-------|------|---------|
| `subscribe` | 关注事件 | 欢迎消息 |
| `unsubscribe` | 取消关注 | 清理用户数据 |
| `enter_chat` | 进入会话 | 初始化会话状态 |
| `click` | 菜单点击 | 执行菜单对应功能 |
| `view` | 链接点击 | 记录用户行为 |

## 成员ID映射

通过回调消息中的FromUserName（userid）识别发送者：

| 姓名 | userid | 部门 |
|------|--------|------|
| 冉启荣 | `ranqirong` | 业务策略中心 |
| 廖彬坚 | `liaobinjian` | 业务策略中心 |
| 王冬梅 | `wangdongmei` | 业务策略中心 |
| 张芃芃 | `zhangpengpeng` | 业务策略中心 |

## 服务器部署

回调服务部署在服务器 `175.27.167.245`：

```bash
# SSH连接
ssh ubuntu@175.27.167.245
# 密码：Yjjt888888

# 回调服务脚本
/home/ubuntu/wecom_callback_server.py

# 住上房回调服务脚本
/home/ubuntu/zhushangfang_callback.py  (端口3006)

# 查看服务状态
ps aux | grep zhushangfang_callback

# 查看日志
tail -f /home/ubuntu/zhushangfang_callback.log

# 健康检查
curl https://data.yjyz.com/zhushangfang/health
```

## 注意事项

1. 消息解密需要正确的EncodingAESKey（43位字符）
2. 回调URL必须支持HTTPS
3. 企业微信要求5秒内响应，超时会重试
4. 敏感信息（Token、EncodingAESKey）注意保密
5. 消息内容使用CDATA包裹，避免XML转义问题

## 更新日志

- **v1.1**（2026-05-13）：新增「住上房」应用（AgentID: 1000078），回调URL: https://data.yjyz.com/zhushangfang
- **v1.0**（2026-04-29）：初始版本，包含完整的消息处理流程
