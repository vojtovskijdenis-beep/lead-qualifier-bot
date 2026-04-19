import os
from dotenv import load_dotenv

load_dotenv()

TELEGRAM_TOKEN = os.getenv("TELEGRAM_TOKEN")
GROQ_API_KEY = os.getenv("GROQ_API_KEY")
MANAGER_CHAT_ID = os.getenv("MANAGER_CHAT_ID")

QUESTIONS = [
    "💰 Какой у вас бюджет на решение? (например: до 50 тыс., 50-200 тыс., от 200 тыс.)",
    "⏱ В какие сроки планируете внедрить? (например: срочно — до 1 месяца, 1-3 месяца, пока изучаем)",
    "🤝 Вы принимаете решение самостоятельно или согласовываете с кем-то?",
]

GROQ_MODEL = "llama-3.3-70b-versatile"
