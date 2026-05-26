from __future__ import annotations

import json
import sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DB_PATH = ROOT / "data" / "tickets.db"
SEED_AD = ROOT / "data" / "ad_users_seed.json"
SEED_SERVERS = ROOT / "data" / "servers.json"


def get_connection() -> sqlite3.Connection:
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> None:
    conn = get_connection()
    conn.executescript(
        """
        CREATE TABLE IF NOT EXISTS ad_users (
            sam TEXT PRIMARY KEY,
            display_name TEXT NOT NULL,
            email TEXT NOT NULL,
            ou TEXT NOT NULL,
            groups TEXT NOT NULL,
            enabled INTEGER NOT NULL DEFAULT 1,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        );

        CREATE TABLE IF NOT EXISTS tickets (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            description TEXT NOT NULL,
            category TEXT NOT NULL,
            priority TEXT NOT NULL,
            status TEXT NOT NULL DEFAULT 'Open',
            requester TEXT NOT NULL,
            assigned_to TEXT,
            server_hostname TEXT,
            ad_sam TEXT,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP,
            updated_at TEXT DEFAULT CURRENT_TIMESTAMP
        );

        CREATE TABLE IF NOT EXISTS ticket_notes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            ticket_id INTEGER NOT NULL,
            author TEXT NOT NULL,
            note TEXT NOT NULL,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (ticket_id) REFERENCES tickets(id)
        );
        """
    )

    count = conn.execute("SELECT COUNT(*) FROM ad_users").fetchone()[0]
    if count == 0:
        users = json.loads(SEED_AD.read_text(encoding="utf-8"))
        for u in users:
            conn.execute(
                """
                INSERT INTO ad_users (sam, display_name, email, ou, groups, enabled)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (
                    u["sam"],
                    u["display_name"],
                    u["email"],
                    u["ou"],
                    json.dumps(u["groups"]),
                    1 if u.get("enabled", True) else 0,
                ),
            )
    conn.commit()
    conn.close()


def load_servers() -> list[dict]:
    return json.loads(SEED_SERVERS.read_text(encoding="utf-8"))
