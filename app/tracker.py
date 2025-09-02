from typing import Dict, Any, List
from . import db

STATUSES = [
    "Wishlist",
    "Applied",
    "Phone Screen",
    "Interview",
    "Offer",
    "Accepted",
    "Rejected",
    "Ghosted",
]

def ensure_db():
    db.init_db()

def add_application(payload: Dict[str, Any]) -> int:
    if not payload.get("status"):
        payload["status"] = "Wishlist"
    return db.create_application(payload)

def get_all(search: str = "", filter_statuses: List[str] = None) -> List[Dict[str, Any]]:
    return db.list_applications(search=search or None, statuses=filter_statuses or None)

def set_status(app_id: int, status: str) -> None:
    db.update_status(app_id, status)

def remove(app_id: int) -> None:
    db.delete_application(app_id)

def get_one(app_id: int) -> Dict[str, Any]:
    return db.get_application(app_id) or {}

def status_counts(apps: List[Dict[str, Any]]) -> Dict[str, int]:
    counts = {s: 0 for s in STATUSES}
    for a in apps:
        s = a.get("status") or "Wishlist"
        counts[s] = counts.get(s, 0) + 1
    counts["Total"] = len(apps)
    return counts
