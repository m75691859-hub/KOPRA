import asyncio
import logging
import random
import os
from telethon import TelegramClient, events, functions
from telethon.tl.types import InputReportReasonSpam

API_ID = int(os.environ.get("API_ID"))
API_HASH = os.environ.get("API_HASH")
BOT_TOKEN = os.environ.get("BOT_TOKEN")

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class SpamBot:
    def __init__(self):
        self.client = TelegramClient("spam_bot", API_ID, API_HASH).start(bot_token=BOT_TOKEN)
        self.stop_flag = False

    async def get_entity(self, username):
        try:
            return await self.client.get_entity(username)
        except Exception as e:
            logger.error(f"خطأ في جلب المستخدم: {e}")
            return None

    async def spam_user(self, target_username, count, message):
        target = await self.get_entity(target_username)
        if not target:
            return "❌ المستخدم غير موجود."
        self.stop_flag = False
        for i in range(count):
            if self.stop_flag:
                return f"⏹️ تم الإيقاف بعد {i} رسالة."
            await self.client.send_message(target, message)
            await asyncio.sleep(random.uniform(0.5, 1.2))
        return f"✅ تم إرسال {count} رسالة إلى {target_username}"

    async def report_user(self, target_username, count):
        target = await self.get_entity(target_username)
        if not target:
            return "❌ المستخدم غير موجود."
        self.stop_flag = False
        for i in range(count):
            if self.stop_flag:
                return f"⏹️ تم الإيقاف بعد {i} بلاغ."
            await self.client(functions.messages.ReportRequest(
                peer=target,
                id=[],
                reason=InputReportReasonSpam(),
                message=f"Spam from @{target_username}"
            ))
            await asyncio.sleep(random.uniform(2, 3))
        return f"✅ تم إرسال {count} بلاغ ضد {target_username}"

    async def run(self):
        @self.client.on(events.NewMessage(pattern='/start'))
        async def start(event):
            await event.reply("🚀 بوت السبام جاهز!\n/spam @user عدد نص\n/report @user عدد\n/stop")

        @self.client.on(events.NewMessage(pattern='/spam (\\S+) (\\d+) (.+)'))
        async def spam_cmd(event):
            target, count, text = event.pattern_match.groups()
            count = int(count)
            if count > 500:
                await event.reply("⚠️ الحد الأقصى 500 رسالة.")
                return
            await event.reply(f"🔄 جاري إرسال {count} رسالة إلى @{target}...")
            res = await self.spam_user(target.replace('@',''), count, text)
            await event.reply(res)

        @self.client.on(events.NewMessage(pattern='/report (\\S+) (\\d+)'))
        async def report_cmd(event):
            target, count = event.pattern_match.groups()
            count = int(count)
            if count > 200:
                await event.reply("⚠️ الحد الأقصى 200 بلاغ.")
                return
            await event.reply(f"🔄 جاري إرسال {count} بلاغ ضد @{target}...")
            res = await self.report_user(target.replace('@',''), count)
            await event.reply(res)

        @self.client.on(events.NewMessage(pattern='/stop'))
        async def stop_cmd(event):
            self.stop_flag = True
            await event.reply("⏸️ تم إيقاف العملية الحالية.")

        logger.info("البوت يعمل...")
        await self.client.run_until_disconnected()

if __name__ == "__main__":
    bot = SpamBot()
    asyncio.run(bot.run())