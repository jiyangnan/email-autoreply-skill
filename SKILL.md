# Email Autoreply Skill

自动回复邮件的 OpenClaw 技能。

## 激活条件

当用户提到以下关键词时激活：
- "自动回复邮件"
- "邮件自动回复"
- "帮我回邮件"
- "email autoreply"

## 使用流程

1. **询问邮箱信息**
   - 邮箱地址
   - 授权码（不是登录密码）
   - 需要自动回复的发件人
   - 回复内容模板

2. **生成配置文件**
   - 创建 `config.json`
   - 设置 IMAP/SMTP 参数

3. **测试连接**
   - 验证邮箱连接
   - 检查授权码有效性

4. **启动服务**
   - 使用 launchd 保活
   - 每60秒检查一次新邮件

5. **监控运行**
   - 查看日志确认正常
   - 提供常用命令

## 配置示例

```json
{
  "qq_email": "313502031@qq.com",
  "qq_auth_code": "jqazdhzxtchrbgfi",
  "target_sender": "jiyangnan@126.com",
  "imap_server": "imap.qq.com",
  "smtp_server": "smtp.qq.com",
  "check_interval": 60
}
```

## 支持的邮箱

| 邮箱 | IMAP服务器 | SMTP服务器 |
|------|-----------|-----------|
| QQ邮箱 | imap.qq.com | smtp.qq.com |
| 126邮箱 | imap.126.com | smtp.126.com |
| 163邮箱 | imap.163.com | smtp.163.com |

## 文件结构

```
email-autoreply/
├── SKILL.md              # 本文件
├── README.md             # 用户文档
├── email_autoreply.py    # 主程序
├── config.json           # 配置文件
└── autoreply_service.sh  # 服务管理脚本
```
