import asyncio
import logging
from telegram import Update, ReplyKeyboardRemove
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    ConversationHandler,
    filters,
    ContextTypes,
)
from config import TELEGRAM_TOKEN, MANAGER_CHAT_ID, QUESTIONS
from lead_analyzer import qualify_lead, build_manager_card

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO,
)
logger = logging.getLogger(__name__)

ASK_NAME, Q1, Q2, Q3 = range(4)


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    context.user_data.clear()
    await update.message.reply_text(
        "👋 Привет! Я помогу подобрать подходящее решение для вашего бизнеса.\n\n"
        "Как вас зовут?",
        reply_markup=ReplyKeyboardRemove(),
    )
    return ASK_NAME


async def ask_name(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    name = update.message.text.strip()
    if not name:
        await update.message.reply_text("Пожалуйста, введите ваше имя.")
        return ASK_NAME

    context.user_data["name"] = name
    context.user_data["answers"] = []

    await update.message.reply_text(
        f"Приятно познакомиться, {name}! 😊\n\n{QUESTIONS[0]}"
    )
    return Q1


async def question_1(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    context.user_data["answers"].append(update.message.text.strip())
    await update.message.reply_text(QUESTIONS[1])
    return Q2


async def question_2(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    context.user_data["answers"].append(update.message.text.strip())
    await update.message.reply_text(QUESTIONS[2])
    return Q3


async def question_3(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    context.user_data["answers"].append(update.message.text.strip())

    name = context.user_data["name"]
    answers = context.user_data["answers"]

    await update.message.reply_text("🔍 Анализирую ваши ответы...")

    try:
        label, reasoning = qualify_lead(name, answers)
        card = build_manager_card(name, answers, label, reasoning)

        await update.message.reply_text(
            "✅ Спасибо! Ваши данные переданы менеджеру.\n"
            "Он свяжется с вами в ближайшее время."
        )

        if MANAGER_CHAT_ID:
            await context.bot.send_message(
                chat_id=int(MANAGER_CHAT_ID),
                text=card,
                parse_mode="HTML",
            )
        else:
            logger.warning("MANAGER_CHAT_ID не задан — карточка лида не отправлена менеджеру.")
            logger.info("Карточка лида:\n%s", card)

    except Exception as e:
        logger.error("Ошибка квалификации: %s", e)
        await update.message.reply_text(
            "⚠️ Произошла ошибка при обработке. Пожалуйста, попробуйте /start ещё раз."
        )

    return ConversationHandler.END


async def cancel(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    await update.message.reply_text(
        "Диалог прерван. Нажмите /start чтобы начать заново.",
        reply_markup=ReplyKeyboardRemove(),
    )
    return ConversationHandler.END


def main() -> None:
    asyncio.set_event_loop(asyncio.new_event_loop())
    app = Application.builder().token(TELEGRAM_TOKEN).build()

    conv_handler = ConversationHandler(
        entry_points=[CommandHandler("start", start)],
        states={
            ASK_NAME: [MessageHandler(filters.TEXT & ~filters.COMMAND, ask_name)],
            Q1: [MessageHandler(filters.TEXT & ~filters.COMMAND, question_1)],
            Q2: [MessageHandler(filters.TEXT & ~filters.COMMAND, question_2)],
            Q3: [MessageHandler(filters.TEXT & ~filters.COMMAND, question_3)],
        },
        fallbacks=[CommandHandler("cancel", cancel)],
    )

    app.add_handler(conv_handler)

    logger.info("Бот запущен...")
    app.run_polling(allowed_updates=Update.ALL_TYPES)


if __name__ == "__main__":
    main()
