import sqlite3
from typing import List, Dict, Any, Optional
from contextlib import contextmanager
from datetime import datetime
from .config import DB_PATH

DDL = """
CREATE TABLE IF NOT EXISTS applications (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    company TEXT NOT NULL,
    role TEXT NOT NULL,
    status TEXT NOT NULL,
    location TEXT,
    link TEXT,
    salary TEXT,
    applied_date TEXT,
    deadline TEXT,
    notes TEXT,
    created_at TEXT DEFAULT (datetime('now')),
    updated_at TEXT DEFAULT (datetime('now'))
);
CREATE INDEX IF NOT EXISTS idx_status ON applications(status);
CREATE INDEX IF NOT EXISTS idx_company ON applications(company);
"""

@contextmanager
def _conn():
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
        conn.commit()
    finally:
        conn.close()

def init_db() -> None:
    with _conn() as c:
        for stmt in DDL.strip().split(";\n"):
            s = stmt.strip()
            if s:
                c.execute(s)

def _row_to_dict(row: sqlite3.Row) -> Dict[str, Any]:
    return {k: row[k] for k in row.keys()}

def create_application(data: Dict[str, Any]) -> int:
    fields = [
        "company","role","status","location","link","salary",
        "applied_date","deadline","notes"
    ]
    placeholders = ",".join(["?"] * len(fields))
    sql = f"""
        INSERT INTO applications ({", ".join(fields)})
        VALUES ({placeholders})
    """
    values = [data.get(f) or "" for f in fields]
    with _conn() as c:
        cur = c.execute(sql, values)
        return cur.lastrowid

def list_applications(
    search: Optional[str] = None,
    statuses: Optional[List[str]] = None,
    order_by: str = "updated_at DESC"
) -> List[Dict[str, Any]]:
    sql = "SELECT * FROM applications"
    params = []
    clauses = []

    if search:
        clauses.append("(company LIKE ? OR role LIKE ? OR notes LIKE ?)")
        like = f"%{search}%"
        params.extend([like, like, like])

    if statuses:
        placeholders = ",".join(["?"] * len(statuses))
        clauses.append(f"status IN ({placeholders})")
        params.extend(statuses)

    if clauses:
        sql += " WHERE " + " AND ".join(clauses)

    sql += f" ORDER BY {order_by}"

    with _conn() as c:
        rows = c.execute(sql, params).fetchall()
        return [_row_to_dict(r) for r in rows]

def get_application(app_id: int) -> Optional[Dict[str, Any]]:
    with _conn() as c:
        row = c.execute("SELECT * FROM applications WHERE id = ?", (app_id,)).fetchone()
        return _row_to_dict(row) if row else None

def update_status(app_id: int, status: str) -> None:
    with _conn() as c:
        c.execute(
            "UPDATE applications SET status = ?, updated_at = ? WHERE id = ?",
            (status, datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S"), app_id),
        )

def update_application(app_id: int, data: Dict[str, Any]) -> None:
    fields = [
        "company","role","status","location","link","salary",
        "applied_date","deadline","notes"
    ]
    sets = ", ".join([f"{f} = ?" for f in fields])
    values = [data.get(f) or "" for f in fields]
    values.append(datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S"))
    values.append(app_id)
    sql = f"UPDATE applications SET {sets}, updated_at = ? WHERE id = ?"
    with _conn() as c:
        c.execute(sql, values)

def delete_application(app_id: int) -> None:
    with _conn() as c:
        c.execute("DELETE FROM applications WHERE id = ?", (app_id,))
