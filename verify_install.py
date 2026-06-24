"""验证安装和语法"""
import sys

print("=" * 60)
print("  Telegram 礼物机器人 — 环境验证")
print("=" * 60)

# 检查 python-telegram-bot
try:
    import telegram
    import telegram.ext
    ver = telegram.__version__
    print(f"✅ python-telegram-bot 版本: {ver}")

    major, minor = map(int, ver.split(".")[:2])
    if major == 21 and minor < 8:
        print(f"⚠️ 版本过低！礼物功能需要 >= 21.8，当前: {ver}")
        sys.exit(1)
    elif major < 21:
        print(f"⚠️ 版本过低！礼物功能需要 >= 21.8，当前: {ver}")
        sys.exit(1)
    else:
        print(f"✅ 版本满足要求 (>= 21.8)")
except ImportError as e:
    print(f"❌ python-telegram-bot 未安装: {e}")
    sys.exit(1)

# 检查主脚本语法
try:
    import ast
    with open("telegram_gift_bot.py", "r") as f:
        source = f.read()
    ast.parse(source)
    lines = source.splitlines()
    print(f"✅ 主脚本语法检查通过 (共 {len(lines)} 行)")

    # 统计功能
    funcs = [l.strip() for l in lines if l.strip().startswith("async def cmd_")]
    print(f"✅ 包含命令处理器: {', '.join(f.replace('async def ', '').replace('(self, update, context):', '') for f in funcs)}")
except SyntaxError as e:
    print(f"❌ 主脚本语法错误: {e}")
    sys.exit(1)

print("=" * 60)
print("🎉 所有检查通过！可以运行：python telegram_gift_bot.py")
print("=" * 60)
