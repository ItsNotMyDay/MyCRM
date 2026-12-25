import asyncio
import logging

from django.conf import settings
from django.core.management.base import BaseCommand

from telegram import Update
from telegram.ext import (
    ApplicationBuilder,
    CommandHandler,
    ContextTypes,
    MessageHandler,
    filters,
)
from telegram.request import HTTPXRequest

from crm.telegram_handler import handle_telegram_payload

logger = logging.getLogger(__name__)


class Command(BaseCommand):
    help = "Запускает Telegram-бота для приёма текстовых сообщений клиентов"

    def handle(self, *args, **options):
        bot_token = settings.TELEGRAM_BOT_TOKEN
        if not bot_token:
            self.stderr.write(self.style.ERROR("Не задан TELEGRAM_BOT_TOKEN."))
            return

        proxy_url = settings.TELEGRAM_PROXY_URL
        if proxy_url:
            # Do not log the proxy URL: it may contain a username and password.
            self.stdout.write(self.style.WARNING("Для Telegram настроен SOCKS-прокси."))
            request = HTTPXRequest(
                proxy=proxy_url,
                connect_timeout=10.0,
                read_timeout=30.0,
                http_version="1.1",
            )
        else:
            request = HTTPXRequest(
                connect_timeout=10.0,
                read_timeout=30.0,
                http_version="1.1",
            )

        application = ApplicationBuilder().token(bot_token).request(request).build()

        async def start_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
            if update.effective_message:
                await update.effective_message.reply_text(
                    "Здравствуйте! Это бот CRM. Ваши сообщения видит менеджер."
                )

        async def message_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
            telegram_user = update.effective_user
            telegram_chat = update.effective_chat
            telegram_message = update.effective_message

            if not telegram_user or not telegram_chat or not telegram_message:
                return
            if not telegram_message.text:
                return

            try:
                await asyncio.to_thread(
                    handle_telegram_payload,
                    username=telegram_user.username,
                    text=telegram_message.text,
                    chat_id=telegram_chat.id,
                )
            except Exception:
                # Do not log Telegram updates or message contents.
                logger.exception("Не удалось обработать входящее сообщение Telegram.")

        application.add_handler(CommandHandler("start", start_handler))
        application.add_handler(
            MessageHandler(filters.TEXT & ~filters.COMMAND, message_handler)
        )

        self.stdout.write(self.style.SUCCESS("Запуск Telegram-бота..."))
        application.run_polling(allowed_updates=Update.ALL_TYPES)
