#!/usr/bin/env python3
"""
╔══════════════════════════════════════════════════════════════════╗
║          Telegram 礼物机器人 (Telegram Gift Bot)                    ║
║          支持：查看可用礼物 / 发送礼物 / 礼物管理                  ║
╚══════════════════════════════════════════════════════════════════╝

功能清单：
  /start        - 启动机器人，显示欢迎信息
  /gifts       - 查看所有可发送的礼物列表
  /send <id>   - 发送指定礼物（需提供用户ID或用户名）
  /balance     - 查看机器人 Stars 余额
  /help        - 显示帮助信息

使用前：
  1. 在 Telegram 搜索 @BotFather，发送 /newbot 创建机器人，获取 BOT_TOKEN
  2. 给机器人充值 Telegram Stars（通过 BotFather 或用户向机器人付款）
  3. 将 BOT_TOKEN 填入下方配置区
  4. 运行：python telegram_gift_bot.py
"""

import asyncio
import json
import logging
import os
import sys
from dataclasses import dataclass, field
from typing import Optional

# ─── 配置区 ───
# 方式一：直接修改下方字符串
BOT_TOKEN = "YOUR_BOT_TOKEN_HERE"
# 方式二：通过环境变量设置（优先）
# export TELEGRAM_BOT_TOKEN="your_token_here"

# 管理员 ID（可接收所有错误通知）
ADMIN_ID: Optional[int] = None  # 填入你的 Telegram 用户 ID

# 日志级别
LOG_LEVEL = "INFO"
# ──────────

# 如果设置了环境变量，优先使用环境变量
BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", BOT_TOKEN)

# 配置日志
logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=getattr(logging, LOG_LEVEL),
)
logger = logging.getLogger(__name__)


@dataclass
class GiftBot:
    """Telegram 礼物机器人核心类"""

    token: str
    admin_id: Optional[int] = None
    available_gifts: list = field(default_factory=list)

    async def init(self):
        """初始化机器人，获取 bot 信息"""
        from telegram import Bot

        self.bot = Bot(token=self.token)
        me = await self.bot.get_me()
        logger.info(f"✅ 机器人初始化成功: @{me.username} (ID: {me.id})")
        await self._refresh_gifts()

    async def _refresh_gifts(self):
        """刷新可用礼物列表"""
        try:
            gifts_obj = await self.bot.get_available_gifts()
            self.available_gifts = gifts_obj.gifts if gifts_obj else []
            logger.info(f"🎁 获取到 {len(self.available_gifts)} 个可用礼物")
        except Exception as e:
            logger.warning(f"获取礼物列表失败: {e}")
            self.available_gifts = []

    # ─── 命令处理器 ───

    async def cmd_start(self, update, context):
        """处理 /start 命令"""
        user = update.effective_user
        welcome_text = (
            "🎉 欢迎使用 Telegram 礼物机器人！\n\n"
            "📋 可用命令：\n"
            "  /gifts - 查看所有可发送的礼物\n"
            "  /send <gift_id> <user_id|@username> - 发送礼物\n"
            "  /balance - 查看 Stars 余额\n"
            "  /help - 显示帮助信息\n\n"
            "💡 示例：\n"
            "  /send premium_1_month 12345678\n"
            "  /send premium_1_month @username\n"
        )
        await update.message.reply_text(welcome_text)
        logger.info(f"用户 {user.id} (@{user.username}) 启动了机器人")

    async def cmd_help(self, update, context):
        """处理 /help 命令"""
        help_text = (
            "📖 Telegram 礼物机器人使用指南\n"
            "━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n\n"
            "🎁 **查看礼物**\n"
            "  /gifts\n"
            "  显示所有可发送的礼物及价格\n\n"
            "🎁 **发送礼物**\n"
            "  /send <gift_id> <接收者>\n"
            "  接收者可以是用户ID或 @username\n\n"
            "💰 **查看余额**\n"
            "  /balance\n"
            "  显示机器人账户的 Stars 余额\n\n"
            "⚠️ 注意：\n"
            "  • 发送礼物需要机器人有 Stars 余额\n"
            "  • 可通过用户向机器人付款来充值\n"
            "  • gift_id 可通过 /gifts 命令查看\n"
        )
        await update.message.reply_text(help_text, parse_mode="Markdown")

    async def cmd_gifts(self, update, context):
        """处理 /gifts 命令 - 显示所有可用礼物"""
        if not self.available_gifts:
            await self._refresh_gifts()

        if not self.available_gifts:
            await update.message.reply_text(
                "❌ 暂无可用礼物，或获取礼物列表失败。\n"
                "请确保机器人已通过 BotFather 配置了 Stars 支付功能。"
            )
            return

        lines = ["🎁 **可用礼物列表**\n━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n"]
        for gift in self.available_gifts:
            sticker_info = ""
            if gift.sticker and gift.sticker.emoji:
                sticker_info = f"  {gift.sticker.emoji}"

            limited_info = ""
            if gift.remaining_count is not None:
                limited_info = f"  |  剩余: {gift.remaining_count}/{gift.total_count}"

            premium_tag = "👑 Premium专属" if gift.is_premium else ""

            lines.append(
                f"\n🆔 `{gift.id}`\n"
                f"  ⭐ {gift.star_count} Stars{sticker_info}{limited_info}\n"
                f"  {premium_tag}"
            )
            if gift.upgrade_star_count:
                lines.append(f"  🔼 升级需额外 {gift.upgrade_star_count} Stars")

        lines.append(
            "\n━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n"
            "💡 发送礼物：/send <gift_id> <user_id|@username>"
        )
        await update.message.reply_text("\n".join(lines), parse_mode="Markdown")

    async def cmd_send(self, update, context):
        """处理 /send 命令 - 发送礼物"""
        args = context.args

        if len(args) < 2:
            await update.message.reply_text(
                "❌ 参数不足！\n\n"
                "正确用法：\n"
                "  /send <gift_id> <user_id|@username> [备注文本]\n\n"
                "示例：\n"
                "  /send premium_1_month 12345678 生日快乐！\n"
                "  /send premium_1_month @username 恭喜发财！"
            )
            return

        gift_id = args[0]
        receiver = args[1]
        text = " ".join(args[2:]) if len(args) > 2 else None

        # 查找礼物
        gift = next((g for g in self.available_gifts if g.id == gift_id), None)
        if not gift:
            await update.message.reply_text(
                f"❌ 未找到 gift_id: `{gift_id}`\n"
                f"请使用 /gifts 查看可用礼物列表。",
                parse_mode="Markdown",
            )
            return

        # 解析接收者
        try:
            if receiver.startswith("@"):
                user_id = receiver  # 用户名
            else:
                user_id = int(receiver)  # 用户 ID
        except ValueError:
            await update.message.reply_text(
                "❌ 无效的用户ID或用户名！\n"
                "用户ID应为数字，用户名应以 @ 开头。"
            )
            return

        # 发送礼物
        status_msg = await update.message.reply_text("⏳ 正在发送礼物...")

        try:
            success = await self.bot.send_gift(
                user_id=user_id,
                gift_id=gift_id,
                text=text,
            )

            if success:
                await status_msg.edit_text(
                    f"✅ **礼物发送成功！**\n\n"
                    f"🎁 礼物: `{gift_id}`\n"
                    f"⭐ 消耗: {gift.star_count} Stars\n"
                    f"👤 接收者: `{receiver}`\n"
                    f"💬 备注: {text or '无'}",
                    parse_mode="Markdown",
                )
                logger.info(
                    f"礼物发送成功: gift_id={gift_id}, "
                    f"receiver={receiver}, stars={gift.star_count}"
                )
            else:
                await status_msg.edit_text("❌ 礼物发送失败（返回 False）")

        except Exception as e:
            error_str = str(e)
            logger.error(f"发送礼物失败: {e}")
            await status_msg.edit_text(
                f"❌ **发送失败**\n\n"
                f"错误: `{error_str}`\n\n"
                f"可能原因：\n"
                f"  • 机器人 Stars 余额不足\n"
                f"  • 礼物已售罄（limited gift）\n"
                f"  • 接收者不存在或无法接收礼物",
                parse_mode="Markdown",
            )

    async def cmd_balance(self, update, context):
        """处理 /balance 命令 - 查看 Stars 余额"""
        try:
            # 通过获取 bot 自身的 star balance
            # 注意：python-telegram-bot 22.x 中可通过 get_my_star_balance 获取
            balance_info = await self.bot.get_my_star_balance()
            await update.message.reply_text(
                f"💰 **机器人 Stars 余额**\n\n"
                f"⭐ 余额: {balance_info.balance} Stars\n"
                f"📊 状态: {'正常' if balance_info.balance > 0 else '余额不足'}",
                parse_mode="Markdown",
            )
        except AttributeError:
            # 如果方法不存在，尝试其他方式
            await update.message.reply_text(
                "⚠️ 当前版本不支持直接查询 Stars 余额。\n"
                "请通过 @BotFather 查看机器人余额。"
            )
        except Exception as e:
            logger.error(f"查询余额失败: {e}")
            await update.message.reply_text(f"❌ 查询余额失败: {e}")

    async def error_handler(self, update, context):
        """全局错误处理"""
        error = context.error
        logger.error(f"异常: {error}", exc_info=True)

        error_msg = f"⚠️ 机器人运行异常: {str(error)[:200]}"
        if self.admin_id:
            try:
                await self.bot.send_message(chat_id=self.admin_id, text=error_msg)
            except Exception:
                pass

    # ─── 主运行循环 ───

    async def run(self):
        """启动机器人"""
        from telegram.ext import (
            Application,
            CommandHandler,
        )

        app = Application.builder().token(self.token).build()

        # 注册命令处理器
        app.add_handler(CommandHandler("start", self.cmd_start))
        app.add_handler(CommandHandler("help", self.cmd_help))
        app.add_handler(CommandHandler("gifts", self.cmd_gifts))
        app.add_handler(CommandHandler("send", self.cmd_send))
        app.add_handler(CommandHandler("balance", self.cmd_balance))

        # 注册错误处理器
        app.add_error_handler(self.error_handler)

        # 启动
        await app.initialize()
        await app.start()
        await app.updater.start_polling()

        logger.info("🤖 机器人已启动，正在监听消息...")
        print("\n" + "━" * 50)
        print("🤖 Telegram 礼物机器人已启动！")
        print("━" * 50)
        print("📋 可用命令：")
        print("  /start   - 启动机器人")
        print("  /gifts   - 查看可用礼物")
        print("  /send    - 发送礼物")
        print("  /balance - 查看 Stars 余额")
        print("  /help    - 帮助信息")
        print("━" * 50)
        print("按 Ctrl+C 停止机器人\n")

        # 保持运行
        try:
            await asyncio.Event().wait()
        except (KeyboardInterrupt, SystemExit):
            print("\n🛑 正在停止机器人...")
            await app.updater.stop()
            await app.stop()
            await app.shutdown()
            print("✅ 机器人已停止")


# ─── 环境检查 ───
def check_environment():
    """检查运行环境"""
    issues = []

    if BOT_TOKEN == "YOUR_BOT_TOKEN_HERE" or not BOT_TOKEN:
        issues.append(
            "❌ BOT_TOKEN 未设置！\n"
            "   请修改脚本中的 BOT_TOKEN，或设置环境变量 TELEGRAM_BOT_TOKEN"
        )

    try:
        import telegram
        from telegram.ext import Application

        ver = telegram.__version__
        if tuple(map(int, ver.split(".")[:2])) < (21, 8):
            issues.append(
                f"⚠️ python-telegram-bot 版本过低 (当前: {ver})\n"
                f"   礼物功能需要 >= 21.8，请运行: pip install -U python-telegram-bot"
            )
    except ImportError:
        issues.append(
            "❌ python-telegram-bot 未安装！\n"
            "   请运行: pip install python-telegram-bot>=22.3"
        )

    return issues


# ─── 主入口 ───
async def main():
    """主函数"""
    # 环境检查
    issues = check_environment()
    if issues:
        print("=" * 60)
        print("⚠️ 环境检查未通过：\n")
        for issue in issues:
            print(issue)
        print("=" * 60)
        sys.exit(1)

    # 创建并运行机器人
    bot = GiftBot(token=BOT_TOKEN, admin_id=ADMIN_ID)
    await bot.init()
    await bot.run()


if __name__ == "__main__":
    asyncio.run(main())
