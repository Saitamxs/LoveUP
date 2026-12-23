"""Скачивает подарки Telegram в один файл gifts.js рядом с index.html.

Запуск (на своём компьютере, не в мини-аппе):
    pip install requests
    python get_gifts.py
Скрипт спросит токен бота и никуда его не сохраняет.
"""
import base64
import gzip
import json
import os
from getpass import getpass

import requests

NEED = ["🌹", "🧸", "🎂", "💐", "🚀", "💍", "🏆", "💎"]

token = os.environ.get("BOT_TOKEN") or getpass("Токен бота: ").strip()
API = f"https://api.telegram.org/bot{token}"


def call(method, **params):
    reply = requests.get(f"{API}/{method}", params=params, timeout=30).json()
    if not reply.get("ok"):
        raise SystemExit(f"Telegram: {reply.get('description')}")
    return reply["result"]


def download(file_id):
    path = call("getFile", file_id=file_id)["file_path"]
    r = requests.get(f"https://api.telegram.org/file/bot{token}/{path}", timeout=30)
    if not r.ok:
        raise SystemExit(f"Не скачался файл: код {r.status_code}")
    return path, r.content


# сначала обычные (не лимитированные), потом самые дешёвые
gifts = sorted(call("getAvailableGifts")["gifts"],
               key=lambda g: ("total_count" in g, g["star_count"]))

result = {}
for emoji in NEED:
    gift = next((g for g in gifts if g["sticker"].get("emoji") == emoji), None)
    if not gift:
        print(emoji, "- нет в каталоге, останется эмодзи")
        continue
    sticker, item = gift["sticker"], {}
    if "thumbnail" in sticker:
        path, data = download(sticker["thumbnail"]["file_id"])
        kind = "webp" if path.endswith(".webp") else "jpeg"
        item["img"] = f"data:image/{kind};base64," + base64.b64encode(data).decode()
    path, data = download(sticker["file_id"])
    if path.endswith(".tgs"):
        item["anim"] = json.loads(gzip.decompress(data))
    result[emoji] = item
    print(emoji, "- готово")

with open("gifts.js", "w", encoding="utf-8") as f:
    f.write("window.GIFTS=" + json.dumps(result, ensure_ascii=False, separators=(",", ":")) + ";")
print("Сохранено в gifts.js")
