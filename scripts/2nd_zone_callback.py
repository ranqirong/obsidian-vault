#!/usr/bin/env python3
"""
企业微信回调服务 - 优居二战区数据应用 (AgentID: 1000073)
回调地址: https://lexiang.yjyz.com/wxcallback
存储: weixiaomin_data.ods_wecom_2nd_zone_messages
"""

import sys
import os

ver = "python%d.%d" % (sys.version_info.major, sys.version_info.minor)
custom_path = "/root/.openclaw/local/lib/%s/dist-packages" % ver
if custom_path not in sys.path:
    sys.path.insert(0, custom_path)

import hashlib
import base64
import struct
import time
import json
import xml.etree.ElementTree as ET
from flask import Flask, request
from Crypto.Cipher import AES
import pymysql

app = Flask(__name__)
sys.stdout.reconfigure(line_buffering=True)

# === 应用配置 ===
TOKEN = "ybvt8UgDohtO3WFgaUFCFhTnKaWYK"
ENCODING_AES_KEY = "TSVpqxMClVNQfxFef9p3n8n84hbwEBQ6VWHm4PrMdrJ"
CORP_ID = "ww08599edfddb8a7f7"
AGENT_ID = "1000073"
AGENT_SECRET = "_p279eOvvfciZogKwKRVA9hzCcRM3CeCQHOw8n8dztA"

# === 数据库配置 ===
DB_CONFIG = {
    "host": "uclaw-db.yjzf.com",
    "port": 3306,
    "user": "weixiaomin",
    "password": "weixiaomin123",
    "database": "weixiaomin_data",
    "charset": "utf8mb4",
}

TABLE_NAME = "ods_wecom_2nd_zone_messages"

def log(msg):
    ts = time.strftime("%Y-%m-%d %H:%M:%S")
    print("[%s] %s" % (ts, msg), flush=True)

def get_db_conn():
    try:
        return pymysql.connect(**DB_CONFIG)
    except Exception as e:
        log("数据库连接失败: %s" % e)
        return None

def init_table():
    conn = get_db_conn()
    if not conn:
        return False
    try:
        cur = conn.cursor()
        cur.execute("""CREATE TABLE IF NOT EXISTS `%s` (
            id BIGINT AUTO_INCREMENT PRIMARY KEY,
            msgid VARCHAR(100) UNIQUE,
            from_user VARCHAR(100),
            to_user VARCHAR(100),
            roomid VARCHAR(100),
            msg_type VARCHAR(50),
            content TEXT,
            event_type VARCHAR(50),
            event_key VARCHAR(500),
            agent_id VARCHAR(50),
            create_time DATETIME,
            raw_data TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4""" % TABLE_NAME)
        conn.commit()
        cur.close()
        log("数据表 %s 已就绪" % TABLE_NAME)
        return True
    except Exception as e:
        log("建表失败: %s" % e)
        return False
    finally:
        conn.close()

def verify_signature(token, timestamp, nonce, echostr):
    sort_list = sorted([token, timestamp, nonce, echostr])
    src = "".join(sort_list)
    return hashlib.sha1(src.encode("utf-8")).hexdigest()

def decrypt(encrypt_str):
    try:
        key_padded = ENCODING_AES_KEY + "=" * (4 - len(ENCODING_AES_KEY) % 4)
        key = base64.b64decode(key_padded)
        cipher = AES.new(key, AES.MODE_CBC, key[:16])
        encrypted = base64.b64decode(encrypt_str)
        decrypted = cipher.decrypt(encrypted)
        pad_len = decrypted[-1]
        decrypted = decrypted[:-pad_len]
        msg_len = struct.unpack(">I", decrypted[16:20])[0]
        msg_content = decrypted[20:20 + msg_len].decode("utf-8")
        from_corp_id = decrypted[20 + msg_len:].decode("utf-8")
        return msg_content, from_corp_id
    except Exception as e:
        log("解密失败: %s" % e)
        return None, None

def safe_text(root, tag):
    val = root.findtext(tag) or ""
    return val.strip()

def extract_event_key(root):
    event_key = root.findtext("EventKey") or ""
    return event_key.strip()

def save_message(xml_str, raw_xml):
    try:
        root = ET.fromstring(xml_str)
        msgid = safe_text(root, "MsgId")
        from_user = safe_text(root, "FromUserName")
        to_user = safe_text(root, "ToUserName")
        msg_type = safe_text(root, "MsgType")

        create_time_str = safe_text(root, "CreateTime")
        create_time = None
        if create_time_str.isdigit():
            ts = int(create_time_str)
            if ts > 1e12:
                ts = ts / 1000
            create_time = time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(ts))

        content = ""
        if msg_type == "text":
            content = safe_text(root, "Content")
        elif msg_type == "image":
            content = json.dumps({"MediaId": safe_text(root, "MediaId"), "PicUrl": safe_text(root, "PicUrl")}, ensure_ascii=False)
        elif msg_type == "voice":
            content = json.dumps({"MediaId": safe_text(root, "MediaId"), "Format": safe_text(root, "Format"), "Recognition": safe_text(root, "Recognition")}, ensure_ascii=False)
        elif msg_type in ("video", "shortvideo"):
            content = json.dumps({"MediaId": safe_text(root, "MediaId"), "ThumbMediaId": safe_text(root, "ThumbMediaId")}, ensure_ascii=False)
        elif msg_type == "location":
            content = json.dumps({"Location_X": safe_text(root, "Location_X"), "Location_Y": safe_text(root, "Location_Y"), "Scale": safe_text(root, "Scale"), "Label": safe_text(root, "Label")}, ensure_ascii=False)
        elif msg_type == "link":
            content = json.dumps({"Title": safe_text(root, "Title"), "Description": safe_text(root, "Description"), "Url": safe_text(root, "Url")}, ensure_ascii=False)
        elif msg_type == "file":
            content = json.dumps({"MediaId": safe_text(root, "MediaId"), "FileExt": safe_text(root, "FileExt"), "FileMd5": safe_text(root, "FileMd5")}, ensure_ascii=False)
        elif msg_type == "event":
            event_type = safe_text(root, "Event")
            content = json.dumps({"EventType": event_type, "EventKey": extract_event_key(root)}, ensure_ascii=False)
        else:
            content = xml_str[:2000]

        event_type = safe_text(root, "Event") if msg_type == "event" else ""
        event_key = extract_event_key(root) if msg_type == "event" else ""
        roomid = safe_text(root, "RoomId") or safe_text(root, "ChatId") or ""

        conn = get_db_conn()
        if not conn:
            return False

        cur = conn.cursor()
        sql = ("INSERT INTO `%s` (msgid, from_user, to_user, roomid, msg_type, content, "
               "event_type, event_key, agent_id, create_time, raw_data) "
               "VALUES (%%s, %%s, %%s, %%s, %%s, %%s, %%s, %%s, %%s, %%s, %%s) "
               "ON DUPLICATE KEY UPDATE "
               "from_user=VALUES(from_user), to_user=VALUES(to_user), "
               "roomid=VALUES(roomid), msg_type=VALUES(msg_type), "
               "content=VALUES(content), event_type=VALUES(event_type), "
               "event_key=VALUES(event_key), agent_id=VALUES(agent_id), "
               "create_time=VALUES(create_time), raw_data=VALUES(raw_data)") % TABLE_NAME
        cur.execute(sql, (
            msgid, from_user, to_user, roomid, msg_type,
            content, event_type, event_key, AGENT_ID,
            create_time, raw_xml[:65000] if raw_xml else ""
        ))
        conn.commit()
        cur.close()
        conn.close()

        summary = content[:80] if content else ""
        log("入库成功: %s... [%s] %s -> %s | %s" % (msgid[:30], msg_type, from_user, roomid or to_user[:20], summary))
        return True

    except Exception as e:
        log("入库失败: %s" % e)
        import traceback
        log(traceback.format_exc())
        return False

@app.route("/wxcallback", methods=["GET", "POST"])
def wx_callback():
    msg_signature = request.args.get("msg_signature", "")
    timestamp = request.args.get("timestamp", "")
    nonce = request.args.get("nonce", "")
    echostr = request.args.get("echostr", "")

    sig_prefix = msg_signature[:20] if msg_signature else ""
    log("\n=== 回调请求 === method=%s sig=%s..." % (request.method, sig_prefix))

    if request.method == "GET" and echostr:
        calc_sig = verify_signature(TOKEN, timestamp, nonce, echostr)
        log("签名匹配: %s" % (calc_sig == msg_signature))
        if calc_sig == msg_signature:
            decrypted, corp = decrypt(echostr)
            log("GET验证通过 corp=%s" % corp)
            return decrypted if decrypted else echostr
        return "sig error", 403

    if request.method == "POST":
        try:
            xml_data = request.data.decode("utf-8")
            log("POST消息长度: %d" % len(xml_data))

            root = ET.fromstring(xml_data)
            encrypt = root.findtext("Encrypt", "")

            if encrypt:
                decrypted_xml, corp = decrypt(encrypt)
                if decrypted_xml:
                    log("解密成功 corp=%s" % corp)
                    log("明文XML: %s" % decrypted_xml[:300])
                    save_message(decrypted_xml, xml_data)
                else:
                    log("解密失败，保存原始XML")
                    save_message(xml_data, xml_data)
            else:
                log("未加密消息，直接保存")
                save_message(xml_data, xml_data)

            return "success"

        except ET.ParseError as e:
            log("XML解析失败: %s" % e)
            return "success"
        except Exception as e:
            log("POST处理异常: %s" % e)
            import traceback
            log(traceback.format_exc())
            return "success"

    return "ok"

@app.route("/health")
def health():
    return {"status": "ok", "service": "2nd-zone-callback", "agent_id": AGENT_ID, "time": time.strftime("%Y-%m-%d %H:%M:%S")}

@app.route("/stats")
def stats():
    try:
        conn = get_db_conn()
        if not conn:
            return {"error": "db connect failed"}
        cur = conn.cursor()
        cur.execute("SELECT COUNT(*) FROM `%s`" % TABLE_NAME)
        total = cur.fetchone()[0]
        cur.execute("SELECT msg_type, COUNT(*) FROM `%s` GROUP BY msg_type" % TABLE_NAME)
        by_type = dict(cur.fetchall())
        cur.close()
        conn.close()
        return {"total": total, "by_type": by_type}
    except Exception as e:
        return {"error": str(e)}

if __name__ == "__main__":
    log("=" * 50)
    log("企业微信回调服务 - 优居二战区数据应用")
    log("AgentID: %s" % AGENT_ID)
    log("Token: %s..." % TOKEN[:8])
    log("数据库: weixiaomin_data.%s" % TABLE_NAME)
    log("监听端口: 3008")
    log("回调地址: https://lexiang.yjyz.com/wxcallback")
    log("=" * 50)
    init_table()
    app.run(host="0.0.0.0", port=3008, debug=False, threaded=True)
