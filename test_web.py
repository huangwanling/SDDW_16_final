"""網頁版的測試：示範用的假 AI 與建置結果。"""
import re
import sys
from pathlib import Path

import pytest

import build_site
import service

sys.path.insert(0, str(Path(__file__).resolve().parent / "web"))
from demo_ai import demo_ai  # noqa: E402


@pytest.mark.parametrize("message, reply", [
    ("我想報名吉他社，我們 2 個人", "吉他社|2"),
    ("羽球社兩位", "羽球社|2"),
    ("我要參加志工社", "志工社|1"),
    ("攝影社 6 人", "攝影社|6"),
    ("攝影社 1.5 人", "攝影社|1.5"),
    ("我想參加活動，3 個人", "未知|3"),
])
def test_demo_ai(message, reply):
    assert demo_ai(message) == reply


def test_demo_ai_works_with_service(tmp_path):
    db_path = str(tmp_path / "test.db")
    assert "共 2 人" in service.register_activity("王小明", "羽球社兩位", db_path, demo_ai)
    assert service.register_activity("王小明", "攝影社 6 人", db_path, demo_ai) == "每次報名 1 到 5 人。"


def test_build_contains_every_file_the_page_loads(tmp_path):
    site = build_site.build(tmp_path / "site")
    app_js = (site / "app.js").read_text(encoding="utf-8")
    python_files = re.findall(r'"(\w+\.py)"', app_js)
    assert "service.py" in python_files
    for name in ["index.html", "style.css", *python_files]:
        assert (site / name).is_file(), name
