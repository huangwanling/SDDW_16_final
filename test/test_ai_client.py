import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from ai_client import make_fake_ai, parse_ai_reply


def test_fake_ai_and_parse_valid():
    fake_ai = make_fake_ai({"我想報名吉他社，我們2個人": "吉他社|2"})
    reply = fake_ai("我想報名吉他社，我們2個人")
    club, count = parse_ai_reply(reply)
    assert club == "吉他社"
    assert count == 2


def test_parse_ai_reply_unknown_club():
    fake_ai = make_fake_ai({"我想報名神秘社": "神秘社|1"})
    reply = fake_ai("我想報名神秘社")
    club, count = parse_ai_reply(reply)
    assert club is None
    assert count == 1


def test_parse_ai_reply_invalid_format():
    club, count = parse_ai_reply("這不是正確格式")
    assert club is None
    assert count is None