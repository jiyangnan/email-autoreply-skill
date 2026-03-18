# Email Autoreply - 邮件自动回复

自动回复邮件的 OpenClaw Skill。支持 QQ邮箱、126邮箱、163邮箱等。

## 功能

- 📧 自动监控新邮件
- 🤖 智能回复指定发件人
- 🔄 后台守护进程，自动保活
- 📝 自定义回复模板

## 安装

```bash
# 复制技能到 OpenClaw skills 目录
cp -r ~/.openclaw/workspace/skills/email-autoreply ~/.openclaw/skills/
```

## 配置

编辑 `config.json`：

```json
{
  "email": "your_qq@qq.com",
  "auth_code": "your_auth_code",
  "target_senders": ["friend@example.com"],
  "reply_template": "您的自定义回复内容",
  "check_interval": 60
}
```

**获取授权码：**
- QQ邮箱：设置 → 账户 → 开启 IMAP/SMTP → 获取授权码
- 126/163邮箱：设置 → POP3/SMTP/IMAP → 开启 → 获取授权码

## 使用

```bash
# 启动服务
python3 ~/.openclaw/skills/email-autoreply/email_autoreply.py

# 查看日志
tail -f ~/.openclaw/skills/email-autoreply/autoreply.log

# 停止服务
kill $(cat ~/.openclaw/skills/email-autoreply/autoreply.pid)
```

## 命令

- `email-autoreply start` - 启动自动回复服务
- `email-autoreply stop` - 停止服务
- `email-autoreply status` - 查看服务状态
- `email-autoreply config` - 编辑配置

## 注意事项

- 授权码不是登录密码
- 首次使用建议先用 `--once` 参数测试
- 支持多邮箱配置

## License

MIT
