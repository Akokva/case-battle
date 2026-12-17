#!/usr/bin/env python3
"""
Автоматическая смена аватарки Telegram-бота по сезонам.

Что делает:
  - определяет текущий сезон по дате (те же даты, что и ивенты в игре)
  - загружает avatars/<season>.jpg через Bot API setMyProfilePhoto

Установка:
  pip install requests

Токен бота: @BotFather -> /mybots -> твой бот -> API Token

Запуск один раз (поставит аватарку под текущий сезон):
  BOT_TOKEN=123456:ABC-DEF python3 change_avatar.py

Ручной выбор сезона:
  BOT_TOKEN=... python3 change_avatar.py --force winter

Режим демона (проверка каждый час, сам переключает сезоны):
  BOT_TOKEN=... python3 change_avatar.py --daemon

Через cron (раз в час):
  0 * * * * cd /path/to/repo && BOT_TOKEN=... python3 change_avatar.py
"""

import os
import sys
import time
from datetime import date

try:
    import requests
except ImportError:
    sys.exit("Нужна библиотека requests: pip install requests")

# Даты сезонов (MM-DD), совпадают с ивентами в index.html
EVENTS = {
    "winter":    ("12-01", "01-14"),
    "halloween": ("10-25", "11-01"),
    "valentine": ("02-10", "02-15"),
    "spring":    ("03-01", "05-31"),
    "summer":    ("06-01", "08-31"),
    "school":    ("08-20", "09-10"),
}


def md(s: str) -> int:
    m, d = s.split("-")
    return int(m) * 100 + int(d)


def current_season(today: date = None) -> str:
    today = today or date.today()
    cur = today.month * 100 + today.day
    for name, (start, end) in EVENTS.items():
        s, e = md(start), md(end)
        if s <= e:
            if s <= cur <= e:
                return name
        else:  # диапазон через новый год (зима)
            if cur >= s or cur <= e:
                return name
    return "default"


def set_avatar(token: str, path: str) -> bool:
    url = f"https://api.telegram.org/bot{token}/setMyProfilePhoto"
    with open(path, "rb") as f:
        r = requests.post(url, files={"photo": f}, timeout=30)
    r.raise_for_status()
    return bool(r.json().get("ok"))


def apply(token: str, season: str, base: str) -> None:
    path = os.path.join(base, season + ".jpg")
    if not os.path.exists(path):
        print(f"[{date.today()}] Нет файла: {path}")
        return
    ok = set_avatar(token, path)
    print(f"[{date.today()}] Аватарка -> {season}: {'OK' if ok else 'FAIL'}")


def main() -> None:
    token = os.environ.get("BOT_TOKEN")
    if not token:
        sys.exit("Укажи токен: BOT_TOKEN=... python3 change_avatar.py")

    base = os.path.join(os.path.dirname(os.path.abspath(__file__)), "avatars")
    args = sys.argv[1:]
    daemon = "--daemon" in args
    force = args[args.index("--force") + 1] if "--force" in args else None

    while True:
        apply(token, force or current_season(), base)
        if not daemon:
            break
        time.sleep(3600)  # проверка каждый час


if __name__ == "__main__":
    main()
