from ai_client import call_groq_ai, parse_ai_reply
from config import CLUB_CAPACITY, DB_PATH, MAX_DESC_LENGTH, MAX_PEOPLE, MIN_PEOPLE
import repository


def register_activity(name: str, message: str, db_path: str = DB_PATH, ai_fn=call_groq_ai) -> str:
    clean_name = (name or "").strip()
    if not clean_name:
        return "請填寫姓名。"

    if not message or not message.strip():
        return "請輸入報名內容。"

    if len(message) > MAX_DESC_LENGTH:
        return "內容太長，請在 100 字以內。"

    try:
        raw_reply = ai_fn(message)
    except Exception:
        return "AI 暫時無法回應，請稍後再試。"

    club, count = parse_ai_reply(raw_reply)
    if not club:
        return "請說明要報名哪個社團（例如：吉他社、熱舞社）。"

    if count is None or isinstance(count, bool) or not (MIN_PEOPLE <= count <= MAX_PEOPLE):
        return "每次報名 1 到 5 人。"

    if repository.has_registered(clean_name, club, db_path):
        return f"{clean_name}已經報名過 {club} 了。"

    stats = {row["club"]: row for row in repository.get_club_counts(db_path)}
    remaining = stats.get(club, {"remaining": CLUB_CAPACITY})["remaining"]
    if count > remaining:
        return f"{club} 只剩 {remaining} 個名額。"

    reg_id = repository.add_registration(clean_name, club, count, db_path)
    return f"已報名 {club}，共 {count} 人，報名編號 {reg_id}。活動前一天會寄提醒信。"


def list_club_quotas(db_path: str = DB_PATH) -> list[list]:
    rows = repository.get_club_counts(db_path)
    return [[r["club"], r["booked"], r["remaining"]] for r in rows]


def cancel_registration(reg_id, db_path: str = DB_PATH) -> str:
    try:
        rid = int(reg_id)
    except (ValueError, TypeError):
        return f"找不到 {reg_id} 號報名。"

    record = repository.get_registration(rid, db_path)
    if not record:
        return f"找不到 {rid} 號報名。"

    repository.delete_registration(rid, db_path)
    return f"已取消 {rid} 號報名，{record['club']} 釋出 {record['count']} 個名額。"
