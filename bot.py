import logging
import os
import glob
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes

from config import TELEGRAM_BOT_TOKEN
from youtube_fetcher import get_comments
from moderator import moderate_comment, detect_language, classify_type, classify_sentiment
# from gemini_api import generate_reply   # <-- Оставляем закомментированным, если хочешь без Gemini

# Загружаем информацию о компании из всех файлов ALTEL/TELE2
COMPANY_INFO = {}
data_folder = r"C:\Users\user\Desktop\аиту\TXT_ALTEL_TELE2\TXT"

for filepath in glob.glob(os.path.join(data_folder, "*.txt")):
    with open(filepath, "r", encoding="utf-8") as f:
        COMPANY_INFO[os.path.basename(filepath)] = f.read()

# Функция поиска ответа в локальных txt
def find_local_answer(comment_text: str):
    comment_lower = comment_text.lower()
    for filename, content in COMPANY_INFO.items():
        if any(word in comment_lower for word in filename.lower().split("_")):
            return f"📄 Нашёл в файле {filename}:\n\n{content[:800]}..."  # ограничим размер
    return None

# Логирование
logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO
)

# Команда /start
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("Привет! 👋 Отправь мне ссылку на видео YouTube, и я соберу комментарии, проведу модерацию и предложу ответы.")

# Обработка ссылки
async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text

    if "youtube.com" not in text and "youtu.be" not in text:
        await update.message.reply_text("❌ Пожалуйста, отправь корректную ссылку на видео YouTube.")
        return

    await update.message.reply_text("🔄 Загружаю комментарии...")

    try:
        comments = get_comments(text, max_results=10)  # берем первые 10 для теста
    except Exception as e:
        await update.message.reply_text(f"⚠️ Ошибка при загрузке: {e}")
        return

    report_lines = []
    for c in comments:
        comment_text = c["text"]
        author = c["author"]
        published_at = c["published_at"]

        # Модерация
        is_bad = moderate_comment(comment_text)

        # Язык
        lang = detect_language(comment_text)

        # Классификация
        ctype = classify_type(comment_text)
        sentiment = classify_sentiment(comment_text)

        # --- Ответ ---
        if is_bad:
            reply = "⚠️ Комментарий отмечен как спам/нарушение."
        else:
            # 1) Пытаемся найти в TXT
            reply = find_local_answer(comment_text)

            # 2) Если не нашли → включаем Gemini
            if not reply:
                reply = "🤖 Нет локальной информации."
                # reply = generate_reply(comment_text, "\n".join(COMPANY_INFO.values()), lang)  # ← включи при необходимости

        # Формируем отчет
        report_lines.append(
            f"👤 {author} ({published_at})\n💬 {comment_text}\n🌍 Язык: {lang}\n📌 Тип: {ctype}\n😊 Тональность: {sentiment}\n🤖 Ответ: {reply}\n---"
        )

    final_report = "\n\n".join(report_lines)
    await update.message.reply_text(final_report[:4000])  # ограничение Telegram
    if len(final_report) > 4000:
        await update.message.reply_text(final_report[4000:8000])

# Запуск бота
def main():
    app = Application.builder().token(TELEGRAM_BOT_TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))

    print("✅ Бот запущен. Нажми Ctrl+C для остановки.")
    app.run_polling()

if __name__ == "__main__":
    main()
