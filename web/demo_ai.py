"""示範模式用的假 AI：不連線，用關鍵字判斷，回覆格式與真正的 AI 相同（社團|人數）。"""
import re

from config import CLUBS

CHINESE_NUMBERS = {
    "一": 1, "二": 2, "兩": 2, "三": 3, "四": 4, "五": 5,
    "六": 6, "七": 7, "八": 8, "九": 9, "十": 10,
}


def demo_ai(message: str) -> str:
    club = next((c for c in CLUBS if c in message), "未知")
    match = re.search(r"(-?\d+(?:\.\d+)?|[一二兩三四五六七八九十])\s*(?:個|位|人|名)", message)
    if not match:
        return f"{club}|1"
    number = match.group(1)
    return f"{club}|{CHINESE_NUMBERS.get(number, number)}"
