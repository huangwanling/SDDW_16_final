"""成員 2 的測試：報名成功訊息與重複報名（使用假的 AI，不會呼叫 Groq）。"""
import pytest

import service
from ai_client import make_fake_ai

MESSAGE = "我想報名羽球社，我們 2 個人"


@pytest.fixture
def db_path(tmp_path):
    return str(tmp_path / "test.db")


@pytest.fixture
def fake_ai():
    return make_fake_ai({MESSAGE: "羽球社|2"})


def test_success_message_includes_reminder(db_path, fake_ai):
    result = service.register_activity("王小明", MESSAGE, db_path, fake_ai)

    assert result.startswith("已報名")
    assert "羽球社" in result
    assert "共 2 人" in result
    assert result.endswith("活動前一天會寄提醒信。")


def test_same_name_cannot_register_same_club_twice(db_path, fake_ai):
    service.register_activity("王小明", MESSAGE, db_path, fake_ai)

    # 姓名前後的空白要先去掉再比對
    result = service.register_activity(" 王小明 ", MESSAGE, db_path, fake_ai)

    assert "已經報名過" in result
    booked = {row[0]: row[1] for row in service.list_club_quotas(db_path)}
    assert booked["羽球社"] == 2


def test_can_register_again_after_cancel(db_path, fake_ai):
    service.register_activity("王小明", MESSAGE, db_path, fake_ai)
    assert "釋出 2 個名額" in service.cancel_registration(1, db_path)

    result = service.register_activity("王小明", MESSAGE, db_path, fake_ai)

    assert result.startswith("已報名")
