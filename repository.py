import sqlite3
from config import CLUBS, CLUB_CAPACITY, DB_PATH


def init_db(db_path: str = DB_PATH) -> None:
    with sqlite3.connect(db_path) as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS registrations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                club TEXT NOT NULL,
                count INTEGER NOT NULL
            )
            """
        )
        conn.commit()


def has_registered(name: str, club: str, db_path: str = DB_PATH) -> bool:
    init_db(db_path)
    with sqlite3.connect(db_path) as conn:
        row = conn.execute(
            "SELECT 1 FROM registrations WHERE name = ? AND club = ? LIMIT 1",
            (name, club),
        ).fetchone()
    return row is not None


def get_club_counts(db_path: str = DB_PATH) -> list[dict]:
    init_db(db_path)
    with sqlite3.connect(db_path) as conn:
        rows = conn.execute(
            "SELECT club, COALESCE(SUM(count), 0) FROM registrations GROUP BY club"
        ).fetchall()
    totals = {club: int(cnt) for club, cnt in rows}
    result = []
    for club in CLUBS:
        booked = totals.get(club, 0)
        remaining = max(0, CLUB_CAPACITY - booked)
        result.append({"club": club, "booked": booked, "remaining": remaining})
    return result


def add_registration(name: str, club: str, count: int, db_path: str = DB_PATH) -> int:
    init_db(db_path)
    with sqlite3.connect(db_path) as conn:
        cur = conn.execute(
            "INSERT INTO registrations (name, club, count) VALUES (?, ?, ?)",
            (name, club, count),
        )
        conn.commit()
        return int(cur.lastrowid)


def get_registration(reg_id: int, db_path: str = DB_PATH):
    init_db(db_path)
    with sqlite3.connect(db_path) as conn:
        row = conn.execute(
            "SELECT id, name, club, count FROM registrations WHERE id = ?",
            (reg_id,),
        ).fetchone()
    if not row:
        return None
    return {"id": row[0], "name": row[1], "club": row[2], "count": int(row[3])}


def delete_registration(reg_id: int, db_path: str = DB_PATH) -> bool:
    init_db(db_path)
    with sqlite3.connect(db_path) as conn:
        cur = conn.execute("DELETE FROM registrations WHERE id = ?", (reg_id,))
        conn.commit()
        return cur.rowcount > 0
