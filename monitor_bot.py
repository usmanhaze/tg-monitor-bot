import os
import asyncio
import logging
from telegram import Bot
from telegram.ext import Application, CommandHandler, MessageHandler, filters

# --- НАСТРОЙКИ ---
# Теперь мы берем данные из переменных окружения Render
TOKEN = os.environ.get("8268300694:AAGbIdX207PNcq-FaqPApRT64eei2bNs26k")
# CHAT_ID должен быть строкой, но для отправки сообщения преобразуется в число
CHAT_ID_STR = os.environ.get("-1002877065292")
if CHAT_ID_STR:
    CHAT_ID = int(CHAT_ID_STR)
else:
    CHAT_ID = None

# Время ожидания в секундах (40 минут = 2400 секунд)
WAIT_TIME_SECONDS = 40 * 60
# --- КОНЕЦ НАСТРОЕК ---

# Настройка логирования для отладки
logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s", level=logging.INFO
)
logger = logging.getLogger(__name__)

# Глобальная переменная для хранения задачи таймера
alert_task = None

async def send_alert(bot: Bot):
    """Отправляет тревожное уведомление пользователю."""
    logger.warning("Таймер сработал! Отправка уведомления.")
    await bot.send_message(chat_id=CHAT_ID, text="🚨 ВНИМАНИЕ! Нет уведомлений от Farm2.0 уже 40 минут! Проверьте систему.")

async def schedule_new_alert(bot: Bot):
    """Планирует новую задачу отправки уведомления."""
    logger.info(f"Таймер установлен на {WAIT_TIME_SECONDS} секунд.")
    await asyncio.sleep(WAIT_TIME_SECONDS)
    await send_alert(bot)

async def start(update, context):
    """Обработчик команды /start."""
    global alert_task
    user_id = update.effective_chat.id
    if user_id != CHAT_ID:
        await update.message.reply_text("Этот бот настроен для личного использования.")
        return
    await update.message.reply_text(
        "👋 Бот-наблюдатель запущен.\n\n"
        "Пересылайте мне сообщения от Farm2.0. Я сброшу 40-минутный таймер при каждом сообщении.\n\n"
        "Если я не получу ничего в течение 40 минут, я пришлю вам уведомление."
    )
    if alert_task:
        alert_task.cancel()
    alert_task = asyncio.create_task(schedule_new_alert(context.bot))

async def reset_timer(update, context):
    """Сбрасывает таймер при получении любого сообщения."""
    global alert_task
    user_id = update.effective_chat.id
    if user_id != CHAT_ID:
        return
    logger.info("Получено сообщение, таймер сброшен.")
    await update.message.reply_text("✅ Таймер сброшен. Жду следующего уведомления от Farm2.0.")
    if alert_task:
        alert_task.cancel()
    alert_task = asyncio.create_task(schedule_new_alert(context.bot))

def main():
    """Основная функция запуска бота."""
    if not TOKEN or not CHAT_ID:
        print("Ошибка: TOKEN или CHAT_ID не установлены в переменных окружения.", flush=True)
        return

    application = Application.builder().token(TOKEN).build()
    application.add_handler(CommandHandler("start", start))
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, reset_timer))
    print("Бот запущен и готов к работе...", flush=True)
    application.run_polling()

if __name__ == "__main__":
    main()