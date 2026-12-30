#!/usr/bin/env python3
"""One-off advance New Year greeting for Telegram and MAX."""
import json
import sys
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo
sys.path.insert(0, str(Path(__file__).resolve().parent))
import post_once as publisher

ROOT = Path(__file__).resolve().parent.parent
STATE = ROOT / "holiday_2027_state.json"
PHOTO = "https://raw.githubusercontent.com/DmiriiX/ivory-bot/main/holiday-media/new_year_2027_ru.jpg"
CAPTION = ("С наступающим Новым 2027 годом!\n\n"
           "Пусть новый год принесёт красоту, вдохновение и радость вам и вашим близким. "
           "Спасибо, что вы с нами!\n\nIVORY ART GALLERY")
TARGET = "https://ivory-art.com/catalog"

def save(state):
    STATE.write_text(json.dumps(state, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

def main():
    now = datetime.now(ZoneInfo("Europe/Moscow"))
    if now.year != 2026 or now.month != 12 or now.day != 31 or now.hour < 15:
        print("Outside the authorized publication window")
        return
    state = json.loads(STATE.read_text(encoding="utf-8")) if STATE.exists() else {"telegram": False, "max": False}
    if all(state.get(k) is True for k in ("telegram", "max")):
        print("Holiday greeting already sent to both channels")
        return
    if any(state.get(k) == "uncertain" for k in ("telegram", "max")):
        sys.exit("Delivery uncertain; check channel before manual retry")
    publisher.FACTS = True
    publisher.BUTTON = "Каталог Ivory Art Gallery"
    post = {"caption": CAPTION, "photo": PHOTO, "public_link": TARGET}
    image = publisher.picture(PHOTO)
    for name, sender in (("telegram", publisher.telegram), ("max", publisher.max_send)):
        if state.get(name) is True:
            continue
        try:
            result, uncertain = sender(post, image)
            ok = bool(result.get("ok")) if name == "telegram" else isinstance(result.get("message"), dict)
        except Exception as exc:
            print(name, "delivery failed:", type(exc).__name__)
            ok, uncertain = False, False
        state[name] = True if ok else ("uncertain" if uncertain else False)
        save(state)
        print(name, "sent" if ok else "uncertain" if uncertain else "failed")
    if not all(state.get(k) is True for k in ("telegram", "max")):
        sys.exit("Partial delivery; state saved for a safe retry")
    print("Holiday greeting delivered to Telegram and MAX")

if __name__ == "__main__":
    main()
