from __future__ import annotations

import json

from .database import get_connection


class ActiveDirectoryService:
    """Mock Active Directory operations for lab/demo (maps to real AD cmdlets in production)."""

    def list_users(self, enabled_only: bool = False) -> list[dict]:
        conn = get_connection()
        query = "SELECT * FROM ad_users"
        if enabled_only:
            query += " WHERE enabled = 1"
        rows = conn.execute(query).fetchall()
        conn.close()
        return [self._row_to_user(r) for r in rows]

    def get_user(self, sam: str) -> dict | None:
        conn = get_connection()
        row = conn.execute("SELECT * FROM ad_users WHERE sam = ?", (sam,)).fetchone()
        conn.close()
        return self._row_to_user(row) if row else None

    def create_user(
        self,
        sam: str,
        display_name: str,
        email: str,
        ou: str,
        groups: list[str],
    ) -> dict:
        conn = get_connection()
        try:
            conn.execute(
                """
                INSERT INTO ad_users (sam, display_name, email, ou, groups, enabled)
                VALUES (?, ?, ?, ?, ?, 1)
                """,
                (sam, display_name, email, ou, json.dumps(groups)),
            )
            conn.commit()
        except Exception as exc:
            conn.close()
            raise ValueError(f"AD create failed (duplicate SAM?): {exc}") from exc
        conn.close()
        return self.get_user(sam)  # type: ignore

    def disable_user(self, sam: str) -> dict:
        conn = get_connection()
        cur = conn.execute("UPDATE ad_users SET enabled = 0 WHERE sam = ?", (sam,))
        conn.commit()
        conn.close()
        if cur.rowcount == 0:
            raise ValueError(f"User not found: {sam}")
        return self.get_user(sam)  # type: ignore

    def add_to_group(self, sam: str, group: str) -> dict:
        user = self.get_user(sam)
        if not user:
            raise ValueError(f"User not found: {sam}")
        groups = user["groups"]
        if group not in groups:
            groups.append(group)
        conn = get_connection()
        conn.execute(
            "UPDATE ad_users SET groups = ? WHERE sam = ?",
            (json.dumps(groups), sam),
        )
        conn.commit()
        conn.close()
        return self.get_user(sam)  # type: ignore

    @staticmethod
    def _row_to_user(row) -> dict:
        return {
            "sam": row["sam"],
            "display_name": row["display_name"],
            "email": row["email"],
            "ou": row["ou"],
            "groups": json.loads(row["groups"]),
            "enabled": bool(row["enabled"]),
            "created_at": row["created_at"],
        }
