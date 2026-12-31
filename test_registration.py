from ai_client import make_fake_ai, parse_ai_reply
import repository
import service


def test_parse_ai_reply():
    assert parse_ai_reply("吉他社|2") == ("吉他社", 2)
    assert parse_ai_reply("不存在|2") == (None, 2)


def test_register_and_cancel_flow(tmp_path):
    db_path = str(tmp_path / "test.db")
    repository.init_db(db_path)

    msg = "我想報名吉他社，共 2 人"
    fake_ai = make_fake_ai({msg: "吉他社|2"})

    ok = service.register_activity("王小明", msg, db_path=db_path, ai_fn=fake_ai)
    assert "報名編號 1" in ok

    dup = service.register_activity("王小明", msg, db_path=db_path, ai_fn=fake_ai)
    assert "已經報名過" in dup

    cancel_msg = service.cancel_registration(1, db_path=db_path)
    assert "釋出 2 個名額" in cancel_msg


def test_validation_order(tmp_path):
    db_path = str(tmp_path / "test.db")
    assert service.register_activity("", "吉他社 2 人", db_path=db_path) == "請填寫姓名。"
    assert service.register_activity("王小明", "   ", db_path=db_path) == "請輸入報名內容。"
    assert service.register_activity("王小明", "a" * 101, db_path=db_path) == "內容太長，請在 100 字以內。"
