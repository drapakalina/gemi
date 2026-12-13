
# Урок 4. Перший запит до Gemini API — стартовий код
# Завдання: дописати функцію ask_ai() за кроками 1–5 з уроку.
import os

import requests

NAME = "АІДА"
TIMEOUT = 30
DEBUG = False


def load_env(path=".env"):
    """Читає пари КЛЮЧ=значення з файлу .env у змінні середовища."""
    if not os.path.exists(path):
        return
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                name, value = line.split("=", 1)
                os.environ.setdefault(name.strip(), value.strip())


load_env()
API_BASE = os.environ.get("GEMINI_API_BASE", "https://generativelanguage.googleapis.com")
API_KEY = os.environ.get("GEMINI_API_KEY", "")
MODEL = os.environ.get("GEMINI_MODEL", "gemini-3.5-flash-lite")


def ask_ai_mock(prompt):
    return "(тестова відповідь) Я зараз без мережі, але уяви, що я відповів."

def explain_error(response):
    """Перетворює код помилки на зрозуміле повідомлення"""
    code = response.status_code
    if code in {400, 401, 403}:
        return "Проблема з ключем API. Покажи помилку викладачеві"
    if code == 404:
        return "Модель не знайдено. Перевір GEMINI_MODEL у файлі .emv"
    if code == 429:
        return "Ліміт вичерпано. Зачекай хвилину і повтори"
    return f"Сервер повернув помилку {code}"


def extract_text(data):
    """Дістає текст відповіді з JSON, який повернув сервер."""
    return data["candidates"][0]["content"]["parts"][0]["text"]


def ask_ai(prompt):
    if not API_KEY:
        return ask_ai_mock(prompt)
    url = f"{API_BASE}/v1beta/models/{MODEL}:generateContent"
    headers = {"x-goog-api-key": API_KEY, "Content-Type": "application/json"}
    body = {"contents": [{"role": "user", "parts": [{"text": prompt}]}]}
    try:
        response = requests.post(url, headers=headers, json=body, timeout=TIMEOUT)
    except requests.RequestException:
        return ask_ai_mock(prompt)
    if DEBUG:
        print(json.dumps(response.json(), ensure_ascii=False, indent=2))
    if response.status_code != 200:
        return explain_error(response)
    try:
        return extract_text(response.json())
    except (KeyError, IndexError):
        return "Модель не повернула текст. Спробуй інакше"






print(f"{NAME}: Привіт! Став запитання. Для виходу напиши «вихід».")
while True:
    user_text = input("Ти: ")
    if user_text.lower() == "вихід":
        print(f"{NAME}: До зустрічі!")
        break
    print(f"{NAME}: {ask_ai(user_text)}")