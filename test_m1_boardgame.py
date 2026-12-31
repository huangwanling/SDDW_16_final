from ai_client import make_fake_ai
import repository
import service


def test_boardgame_club_registration_with_fake_ai(tmp_path):
    db_path = str(tmp_path / "test_boardgame.db")
    repository.init_db(db_path)

    msg = "我想報名桌遊社，3 個人"
    fake_ai = make_fake_ai({msg: "桌遊社|3"})

    result = service.register_activity("林小華", msg, db_path=db_path, ai_fn=fake_ai)
    assert "報名編號 1" in result
    assert "桌遊社" in result
