# 企业微信智能机器人 - 接收消息开发文档

**文档来源**: https://developer.work.weixin.qq.com/document/path/100719
**最后更新**: 2026/05/18
**整理时间**: 2026-06-25

---

## 概述

当用户与智能机器人发生交互（发送消息）时，交互事件将**加密回调**给机器人的「接收消息URL」。机器人服务通过接收并处理回调消息，实现自定义功能。

### 支持的回调场景

| 场景 | 说明 |
|------|------|
| 群聊@机器人 | 用户群里@智能机器人发送文本/图文混排消息 |
| 单聊文本 | 用户单聊中向机器人发送文本消息 |
| 单聊图文混排 | 用户单聊中向机器人发送图文混排消息 |
| 单聊图片 | 用户单聊中向机器人发送图片消息 |
| 单聊语音 | 用户单聊中向机器人发送语音消息 |
| 单聊文件 | 用户单聊中向机器人发送本地文件消息 |
| 单聊视频 | 用户单聊中向机器人发送视频消息 |
| 引用消息 | 用户群里@机器人或单聊中发送引用消息 |

### 交互流程

1. 用户发送支持的消息类型 → 企微后台向开发者回调URL推送消息
2. **用户跟同一个智能机器人最多同时有三条消息交互中**
3. 开发者回调URL接收到新消息后：
   - 可选择生成**流式消息回复**，调用大模型/AI Agent
   - 或直接回复**模板卡片消息**
4. 若回复包含流式消息，企微会不断推送**流式消息刷新**（最多等6分钟，超时结束推送）

> ⚠️ **接收消息与被动回复消息都是加密的**，加密方式参考「回调和回复的加解密方案」
> ⚠️ 请妥善保管 URL、Token、Encoding-AESKey，切勿轻易透露给他人

---

## 消息推送 - 公共参数

所有消息类型的回调都包含以下公共参数：

| 参数 | 说明 |
|------|------|
| `msgid` | 本次回调的唯一性标志，**开发者需据此进行事件排重**（可能因为网络等原因重复回调） |
| `aibotid` | 智能机器人id |
| `chatid` | 会话id，**仅群聊类型时候返回** |
| `chattype` | 会话类型：`single`（单聊）/ `group`（群聊） |
| `from.userid` | 操作者的userid。如果机器人创建者为企业超级管理员，则为明文userid；否则为加密userid（可通过自建应用与智能机器人的对接转为明文） |
| `response_url` | **支持主动回复消息的临时url** |
| `msgtype` | 消息类型：text/image/mixed/voice/file/video |
| `quote` | 引用内容（可选），若用户引用了其他消息则有该字段 |

---

## 各消息类型详解

### 1. 文本消息 (msgtype: "text")

```json
{
  "msgid": "CAIQ16HMjQYY/NGagIOAgAMgq4KM0AI=",
  "aibotid": "AIBOTID",
  "chatid": "CHATID",
  "chattype": "group",
  "from": { "userid": "USERID" },
  "response_url": "RESPONSEURL",
  "msgtype": "text",
  "text": { "content": "@RobotA hello robot" },
  "quote": { "msgtype": "text", "text": { "content": "这是今日的测试情况" } }
}
```

### 2. 图片消息 (msgtype: "image")

> ⚠️ 该消息类型**仅支持单聊**中发送

```json
{
  "msgid": "...",
  "aibotid": "AIBOTID",
  "chattype": "single",
  "from": { "userid": "USERID" },
  "response_url": "RESPONSEURL",
  "msgtype": "image",
  "image": {
    "url": "https://ww-aibot-img-1258476243.cos.ap-guangzhou.myqcloud.com/..."
  }
}
```

### 3. 图文混排消息 (msgtype: "mixed")

```json
{
  "msgid": "...",
  "aibotid": "AIBOTID",
  "chatid": "CHATID",
  "chattype": "group",
  "from": { "userid": "USERID" },
  "response_url": "RESPONSEURL",
  "msgtype": "mixed",
  "mixed": {
    "msg_item": [
      { "msgtype": "text", "text": { "content": "@机器人 这是今日的测试情况" } },
      { "msgtype": "image", "image": { "url": "URL" } }
    ]
  },
  "quote": { ... }
}
```

### 4. 语音消息 (msgtype: "voice")

> ⚠️ 该消息类型**仅支持单聊**中发送
> ⚠️ 语音已自动转换为文本内容

```json
{
  "msgid": "...",
  "aibotid": "AIBOTID",
  "chattype": "single",
  "from": { "userid": "USERID" },
  "response_url": "RESPONSEURL",
  "msgtype": "voice",
  "voice": { "content": "这是语音转成文本的内容" }
}
```

### 5. 文件消息 (msgtype: "file")

> ⚠️ 该消息类型**仅支持单聊**中发送
> ️ 智能机器人目前**仅支持100M大小以内**的文件回调

```json
{
  "msgid": "...",
  "aibotid": "AIBOTID",
  "chattype": "single",
  "from": { "userid": "USERID" },
  "response_url": "RESPONSEURL",
  "msgtype": "file",
  "file": { "url": "https://..." }
}
```

### 6. 视频消息 (msgtype: "video")

> ⚠️ 该消息类型**仅支持单聊**中发送
> ⚠️ 智能机器人目前**仅支持100M大小以内**的视频回调

```json
{
  "msgid": "...",
  "aibotid": "AIBOTID",
  "chattype": "single",
  "from": { "userid": "USERID" },
  "response_url": "RESPONSEURL",
  "msgtype": "video",
  "video": { "url": "https://..." }
}
```

---

## 结构体说明

### 文本
```json
{ "content": "文本消息内容" }
```

### 图片/文件/视频
```json
{ "url": "下载URL" }
```

> ⚠️ **下载URL重要说明**：
> - 该URL**五分钟内有效**
> - 获取到的文件是**已加密的**，不能直接打开
> - 加密AESKey与回调加解密的AESKey相同
> - 加密方式：**AES-256-CBC**，数据采用**PKCS#7**填充至32字节的倍数
> - IV初始向量大小为16字节，取AESKey前16字节

### 图文混排
```json
{
  "msg_item": [
    { "msgtype": "text", "text": { "content": "..." } },
    { "msgtype": "image", "image": { "url": "URL" } }
  ]
}
```

### 语音
```json
{ "content": "语音转换成文本的内容" }
```

### 引用
```json
{
  "msgtype": "text/image/mixed/voice/file/video",
  "text": { "content": "..." },
  "image": { "url": "URL" },
  "mixed": { "msg_item": [...] },
  "voice": { "content": "..." },
  "file": { "url": "URL" },
  "video": { "url": "URL" }
}
```

---

## 关键要点总结

1. **排重**: 必须根据 `msgid` 进行事件排重（网络原因可能重复回调）
2. **并发限制**: 用户跟同一个智能机器人**最多同时有三条消息交互中**
3. **超时**: 流式消息回复最多等**6分钟**，超时结束推送
4. **文件/视频限制**: 仅支持 **100M以内** 的文件和视频回调
5. **URL有效期**: 图片/文件/视频的下载URL **五分钟内有效**
6. **加密**: 下载的文件是AES-256-CBC加密的，需用回调的AESKey解密
7. **会话类型**: 图片/语音/文件/视频消息**仅支持单聊**
8. **response_url**: 回调中包含临时回复URL，用于主动回复消息
9. **userid加密**: 非超级管理员创建的机器人，from.userid 是加密的

---

## 相关文档链接

- 回调和回复的加解密方案
- 流式消息回复
- 模板卡片消息
- 自建应用与智能机器人的对接
