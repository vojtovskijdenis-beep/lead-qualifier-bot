from groq import Groq
from config import GROQ_API_KEY, GROQ_MODEL

client = Groq(api_key=GROQ_API_KEY)

SYSTEM_PROMPT = """Ты эксперт по квалификации лидов в B2B продажах.
На основе ответов потенциального клиента определи метку лида:

🔥 ГОРЯЧИЙ — большой бюджет (от 100 тыс.), сжатые сроки (до 1 мес.), принимает решение сам
🌡 ТЁПЛЫЙ — средний бюджет, средние сроки (1-3 мес.), есть согласование
❄️ ХОЛОДНЫЙ — малый бюджет, неопределённые сроки, не является ЛПР

Ответь СТРОГО одним из трёх вариантов: ГОРЯЧИЙ, ТЁПЛЫЙ или ХОЛОДНЫЙ.
После метки добавь краткое обоснование (1-2 предложения)."""


def qualify_lead(name: str, answers: list[str]) -> tuple[str, str]:
    """Returns (label, reasoning)."""
    user_content = f"""Имя клиента: {name}

Вопрос 1 (бюджет): {answers[0]}
Вопрос 2 (сроки): {answers[1]}
Вопрос 3 (ЛПР): {answers[2]}"""

    response = client.chat.completions.create(
        model=GROQ_MODEL,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": user_content},
        ],
        temperature=0.2,
        max_tokens=200,
    )

    full_text = response.choices[0].message.content.strip()

    if "ГОРЯЧИЙ" in full_text:
        label = "🔥 ГОРЯЧИЙ"
    elif "ТЁПЛЫЙ" in full_text:
        label = "🌡 ТЁПЛЫЙ"
    else:
        label = "❄️ ХОЛОДНЫЙ"

    reasoning = full_text.split("\n", 1)[-1].strip() if "\n" in full_text else ""
    return label, reasoning


def build_manager_card(name: str, answers: list[str], label: str, reasoning: str) -> str:
    questions_short = ["Бюджет", "Сроки", "Решение"]
    lines = [
        "📋 <b>Новый лид из бота</b>",
        "",
        f"👤 <b>Имя:</b> {name}",
        "",
    ]
    for q, a in zip(questions_short, answers):
        lines.append(f"<b>{q}:</b> {a}")

    lines += [
        "",
        f"<b>Квалификация:</b> {label}",
    ]
    if reasoning:
        lines.append(f"<i>{reasoning}</i>")

    return "\n".join(lines)
