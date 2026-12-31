import os
import urllib.request
import json
from config import CLUBS, GROQ_MODEL, MAX_PEOPLE, MIN_PEOPLE


def _load_env_key() -> str:
    key = os.getenv("GROQ_API_KEY", "").strip()
    if key:
        return key
    if os.path.exists(".env"):
        with open(".env", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if line.startswith("GROQ_API_KEY="):
                    return line.split("=", 1)[1].strip().strip('"').strip("'")
    return ""


def parse_ai_reply(reply: str) -> tuple[str | None, int | None]:
    if not reply or "|" not in reply:
        return None, None
    parts = [p.strip() for p in reply.strip().split("|", 1)]
    club_raw, count_raw = parts[0], parts[1]
    club = club_raw if club_raw in CLUBS else None
    try:
        count = int(count_raw)
    except (ValueError, TypeError):
        count = None
    return club, count


def call_groq_ai(message: str) -> str:
    api_key = _load_env_key()
    if not api_key:
        raise RuntimeError("Missing GROQ_API_KEY")

    prompt = (
        f"社團清單：{', '.join(CLUBS)}。"
        f"請只回傳一行格式：社團|人數（例如 吉他社|2），人數需為 {MIN_PEOPLE}-{MAX_PEOPLE} 的整數；"
        "沒有寫人數時，人數為 1。"
        "若無法判斷社團請回 未知|0。"
    )
    payload = {
        "model": GROQ_MODEL,
        "temperature": 0,
        "messages": [
            {"role": "system", "content": prompt},
            {"role": "user", "content": message},
        ],
    }
    req = urllib.request.Request(
        "https://api.groq.com/openai/v1/chat/completions",
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
            "User-Agent": "Mozilla/5.0",
        },
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=20) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    return data["choices"][0]["message"]["content"].strip()


def make_fake_ai(mapping: dict[str, str]):
    def _fake_ai(message: str) -> str:
        if message not in mapping:
            raise RuntimeError("Fake AI error")
        return mapping[message]
    return _fake_ai
