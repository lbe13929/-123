# Telegram 礼物机器人 (Telegram Gift Bot)

一个基于 `python-telegram-bot` 的 Telegram 礼物管理机器人，支持查看可用礼物、发送礼物、查询余额等功能。

## 🎁 功能特性

| 命令 | 说明 |
|---|---|
| `/start` | 启动机器人，显示欢迎信息 |
| `/gifts` | 查看所有可发送的礼物列表及价格 |
| `/send <gift_id> <user_id|@username> [备注]` | 发送指定礼物给指定用户 |
| `/balance` | 查看机器人 Telegram Stars 余额 |
| `/help` | 显示详细帮助信息 |

## 📋 前置准备

### 1. 创建 Telegram Bot

1. 在 Telegram 中搜索 **@BotFather**
2. 发送 `/newbot` 命令
3. 按提示设置机器人名称和用户名
4. BotFather 会返回一个 **BOT_TOKEN**，保存好它

### 2. 为机器人充值 Stars

- 用户可以通过 Telegram 向机器人发送 Stars
- 或通过 BotFather 配置支付功能
- **发送礼物需要机器人有 Stars 余额**

### 3. 安装依赖

```bash
pip install python-telegram-bot>=22.3
```

> ⚠️ 礼物功能需要 `python-telegram-bot >= 21.8`，推荐使用最新版 22.3+

## 🚀 快速开始

### 方式一：直接修改脚本

1. 打开 `telegram_gift_bot.py`
2. 找到配置区，将 `YOUR_BOT_TOKEN_HERE` 替换为你的 BOT_TOKEN
3. （可选）设置 `ADMIN_ID` 为你自己的 Telegram 用户 ID

```python
BOT_TOKEN = "123456:ABCdefGHIjklMNOpqrsTUVwxyZ"
ADMIN_ID = 12345678  # 你的 Telegram 用户 ID
```

### 方式二：使用环境变量

```bash
export TELEGRAM_BOT_TOKEN="your_bot_token_here"
python telegram_gift_bot.py
```

### 运行

```bash
python telegram_gift_bot.py
```

看到以下输出说明启动成功：

```
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
🤖 Telegram 礼物机器人已启动！
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
📋 可用命令：
  /start   - 启动机器人
  /gifts   - 查看可用礼物
  /send    - 发送礼物
  /balance - 查看 Stars 余额
  /help    - 帮助信息
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
按 Ctrl+C 停止机器人
```

## 📖 使用示例

### 查看可用礼物

```
/gifts
```

返回所有可发送的礼物列表，包含 gift_id、Stars 价格、是否限量等信息。

### 发送礼物（通过用户 ID）

```
/send premium_1_month 12345678 生日快乐！
```

### 发送礼物（通过用户名）

```
/send premium_1_month @username 恭喜发财！
```

### 查看余额

```
/balance
```

## 🔧 常见问题排查

| 问题 | 原因 | 解决方案 |
|---|---|---|
| `BOT_TOKEN 未设置` | 未配置 Token | 修改脚本或设置环境变量 |
| `礼物发送失败` | Stars 余额不足 | 向机器人充值 Stars |
| `未找到 gift_id` | 礼物 ID 错误 | 先用 `/gifts` 查看可用礼物 |
| `python-telegram-bot 版本过低` | 版本不支持礼物 API | `pip install -U python-telegram-bot` |
| `STARGIFT_USAGE_LIMITED` | 限量礼物已售罄 | 选择其他礼物 |

## ⚙️ 进阶配置

### 部署到云服务器

```bash
# 使用 systemd 守护进程
sudo nano /etc/systemd/system/telegram-gift-bot.service
```

```ini
[Unit]
Description=Telegram Gift Bot
After=network.target

[Service]
Type=simple
User=ubuntu
WorkingDirectory=/path/to/bot
Environment="TELEGRAM_BOT_TOKEN=your_token"
ExecStart=/usr/bin/python3 telegram_gift_bot.py
Restart=always

[Install]
WantedBy=multi-user.target
```

```bash
sudo systemctl enable telegram-gift-bot
sudo systemctl start telegram-gift-bot
sudo systemctl status telegram-gift-bot
```

### 使用 Docker 部署

```dockerfile
FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY telegram_gift_bot.py .
CMD ["python", "telegram_gift_bot.py"]
```

```bash
docker build -t telegram-gift-bot .
docker run -d --name gift-bot \
  -e TELEGRAM_BOT_TOKEN="your_token" \
  telegram-gift-bot
```

## 📝 技术栈

- **Python 3.8+**
- **python-telegram-bot 22.3+**
- **Telegram Bot API 8.0+**（Gifts 功能）

## 🔐 安全提醒

1. ⚠️ **永远不要将 BOT_TOKEN 硬编码到代码中并提交到 Git**
2. ⚠️ 建议使用环境变量或 `.env` 文件管理敏感信息
3. ⚠️ 生产环境建议设置 `ADMIN_ID`，只接收管理员指令
4. ⚠️ 定期轮换 BOT_TOKEN（通过 @BotFather）

## 📚 参考文档

- [Telegram Bot API - sendGift](https://core.telegram.org/bots/api#sendgift)
- [Telegram Bot API - getAvailableGifts](https://core.telegram.org/bots/api#getavailablegifts)
- [python-telegram-bot 文档](https://docs.python-telegram-bot.org/)
- [BotFather 官方文档](https://core.telegram.org/bots#6-botfather)

## 📄 License

MIT License
