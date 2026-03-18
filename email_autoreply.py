#!/usr/bin/env python3
"""
QQ邮箱自动回复脚本
只回复来自指定发件人的邮件
"""

import imaplib
import smtplib
import email
from email.mime.text import MIMEText
from email.header import decode_header
import time
import os
from datetime import datetime, timedelta
import json

# ========== 配置 ==========
CONFIG = {
    "qq_email": "313502031@qq.com",
    "qq_auth_code": "jqazdhzxtchrbgfi",  # QQ邮箱授权码
    "target_sender": "jiyangnan@126.com",  # 只回复这个发件人
    "imap_server": "imap.qq.com",
    "smtp_server": "smtp.qq.com",
    "check_interval": 60,  # 检查间隔（秒）
}

REPLY_TEMPLATE = """您好，

感谢您的来信，我已收到您的邮件。

如有紧急事项，请通过其他方式联系我。

—— AI 助手代回
"""

# 状态文件（记录已回复的邮件ID，避免重复回复）
STATE_FILE = os.path.expanduser("~/.openclaw/workspace/email_autoreply_state.json")


def load_state():
    """加载已回复邮件的状态"""
    if os.path.exists(STATE_FILE):
        try:
            with open(STATE_FILE, 'r', encoding='utf-8') as f:
                return json.load(f)
        except:
            return {"replied_ids": [], "last_check": None}
    return {"replied_ids": [], "last_check": None}


def save_state(state):
    """保存已回复邮件的状态"""
    os.makedirs(os.path.dirname(STATE_FILE), exist_ok=True)
    with open(STATE_FILE, 'w', encoding='utf-8') as f:
        json.dump(state, f, ensure_ascii=False, indent=2)


def decode_email_subject(subject):
    """解码邮件主题"""
    if subject is None:
        return "(无主题)"
    decoded_parts = decode_header(subject)
    subject_str = ""
    for part, charset in decoded_parts:
        if isinstance(part, bytes):
            subject_str += part.decode(charset or 'utf-8', errors='ignore')
        else:
            subject_str += part
    return subject_str


def decode_email_address(addr):
    """解码邮件地址"""
    if addr is None:
        return ""
    decoded_parts = decode_header(addr)
    addr_str = ""
    for part, charset in decoded_parts:
        if isinstance(part, bytes):
            addr_str += part.decode(charset or 'utf-8', errors='ignore')
        else:
            addr_str += part
    return addr_str


def get_sender_email(msg):
    """获取发件人邮箱地址"""
    from_header = msg.get('From', '')
    # 提取邮箱地址（处理 "Name <email@example.com>" 格式）
    if '<' in from_header and '>' in from_header:
        start = from_header.find('<') + 1
        end = from_header.find('>')
        return from_header[start:end].lower().strip()
    return from_header.lower().strip()


def connect_imap():
    """连接IMAP服务器"""
    mail = imaplib.IMAP4_SSL(CONFIG["imap_server"])
    mail.login(CONFIG["qq_email"], CONFIG["qq_auth_code"])
    mail.select('inbox')
    return mail


def connect_smtp():
    """连接SMTP服务器"""
    smtp = smtplib.SMTP_SSL(CONFIG["smtp_server"], 465)
    smtp.login(CONFIG["qq_email"], CONFIG["qq_auth_code"])
    return smtp


def send_reply(smtp, to_email, original_subject):
    """发送自动回复"""
    msg = MIMEText(REPLY_TEMPLATE, 'plain', 'utf-8')
    msg['From'] = CONFIG["qq_email"]
    msg['To'] = to_email
    msg['Subject'] = f"Re: {original_subject}"
    
    smtp.send_message(msg)
    print(f"✅ 已回复: {to_email} | 主题: {original_subject}")


def check_and_reply():
    """检查新邮件并自动回复"""
    state = load_state()
    replied_ids = set(state.get("replied_ids", []))
    
    try:
        # 连接IMAP
        mail = connect_imap()
        print(f"\n[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] 检查新邮件...")
        
        # 搜索最近24小时的所有邮件
        since_date = (datetime.now() - timedelta(hours=24)).strftime("%d-%b-%Y")
        status, messages = mail.search(None, f'(SINCE {since_date})')
        
        if status != 'OK' or not messages[0]:
            print("  没有新邮件")
            mail.logout()
            return
        
        email_ids = messages[0].split()
        print(f"  发现 {len(email_ids)} 封未读邮件")
        
        # 连接SMTP（用于发送回复）
        smtp = connect_smtp()
        
        new_replies = 0
        
        for email_id in email_ids:
            email_id_str = email_id.decode()
            
            # 跳过已回复的
            if email_id_str in replied_ids:
                continue
            
            # 获取邮件内容
            status, msg_data = mail.fetch(email_id, '(RFC822)')
            if status != 'OK':
                continue
            
            raw_email = msg_data[0][1]
            msg = email.message_from_bytes(raw_email)
            
            # 获取发件人
            sender = get_sender_email(msg)
            subject = decode_email_subject(msg.get('Subject', ''))
            
            print(f"  发件人: {sender} | 主题: {subject}")
            
            # 检查是否是需要回复的发件人
            if sender == CONFIG["target_sender"]:
                print(f"  → 匹配目标发件人，准备回复...")
                try:
                    send_reply(smtp, sender, subject)
                    replied_ids.add(email_id_str)
                    new_replies += 1
                    
                    # 标记为已读
                    mail.store(email_id, '+FLAGS', '\\Seen')
                except Exception as e:
                    print(f"  ❌ 回复失败: {e}")
            else:
                print(f"  → 跳过（非目标发件人）")
        
        # 保存状态
        state["replied_ids"] = list(replied_ids)
        state["last_check"] = datetime.now().isoformat()
        save_state(state)
        
        # 关闭连接
        smtp.quit()
        mail.logout()
        
        if new_replies > 0:
            print(f"  本次共回复 {new_replies} 封邮件")
        else:
            print("  没有需要回复的邮件")
            
    except Exception as e:
        print(f"❌ 错误: {e}")


def run_daemon():
    """守护模式运行"""
    print("=" * 50)
    print("QQ邮箱自动回复服务启动")
    print(f"监控邮箱: {CONFIG['qq_email']}")
    print(f"只回复: {CONFIG['target_sender']}")
    print(f"检查间隔: {CONFIG['check_interval']}秒")
    print("=" * 50)
    
    while True:
        try:
            check_and_reply()
        except Exception as e:
            print(f"❌ 检查失败: {e}")
        
        time.sleep(CONFIG["check_interval"])


if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 1 and sys.argv[1] == "--once":
        # 单次运行模式
        check_and_reply()
    else:
        # 守护模式
        run_daemon()
