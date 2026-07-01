#!/usr/bin/env python3
"""通过企业微信"优居数据"应用号发送消息"""

import argparse
import json
import urllib.request
import urllib.error
import sys

CORPID = "ww08599edfddb8a7f7"
SECRET = "9JC0zgRmhlZdtLR3cotpfilHEKTOeJ-mliH-SC-nlo8"
AGENTID = 1000072
API_BASE = "https://qyapi.weixin.qq.com/cgi-bin"


def get_access_token() -> str:
    url = f"{API_BASE}/gettoken?corpid={CORPID}&corpsecret={SECRET}"
    req = urllib.request.Request(url)
    with urllib.request.urlopen(req) as resp:
        data = json.loads(resp.read().decode())
    if data.get("errcode", 0) != 0:
        raise RuntimeError(f"获取token失败: {data}")
    return data["access_token"]


def send_message(user: str, content: str, msg_type: str = "text") -> dict:
    token = get_access_token()
    url = f"{API_BASE}/message/send?access_token={token}"

    body: dict = {
        "touser": user,
        "msgtype": msg_type,
        "agentid": AGENTID,
        "safe": 0,
    }

    if msg_type == "text":
        body["text"] = {"content": content}
    elif msg_type == "markdown":
        body["markdown"] = {"content": content}
    elif msg_type == "textcard":
        # content格式: title|description|url
        parts = content.split("|", 2)
        body["textcard"] = {
            "title": parts[0],
            "description": parts[1] if len(parts) > 1 else "",
            "url": parts[2] if len(parts) > 2 else "",
            "btntxt": "详情",
        }

    payload = json.dumps(body, ensure_ascii=False).encode("utf-8")
    req = urllib.request.Request(url, data=payload, headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req) as resp:
        return json.loads(resp.read().decode())


def main():
    parser = argparse.ArgumentParser(description="通过优居数据应用发送企微消息")
    parser.add_argument("-u", "--user", default="ranqirong", help="接收用户ID（默认: ranqirong）")
    parser.add_argument("-m", "--msg", required=True, help="消息内容")
    parser.add_argument("-t", "--type", default="text", choices=["text", "markdown", "textcard"], help="消息类型")
    args = parser.parse_args()

    result = send_message(args.user, args.msg, args.type)
    if result.get("errcode", 0) == 0:
        print(f"✅ 发送成功 msgid: {result.get('msgid', 'N/A')}")
    else:
        print(f"❌ 发送失败: errcode={result.get('errcode')} errmsg={result.get('errmsg')}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
