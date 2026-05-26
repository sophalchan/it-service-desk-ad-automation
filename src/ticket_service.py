from __future__ import annotations

from datetime import datetime, timezone

from .database import get_connection


VALID_STATUS = {"Open", "In Progress", "Resolved", "Closed"}
VALID_PRIORITY = {"Low", "Medium", "High", "Critical"}
VALID_CATEGORY = {"Active Directory", "Server", "Network", "Access", "Other"}


class TicketService:
    def create(
        self,
        title: str,
        description: str,
        category: str,
        priority: str,
        requester: str,
        server_hostname: str | None = None,
        ad_sam: str | None = None,
        assigned_to: str | None = None,
    ) -> dict:
        if category not in VALID_CATEGORY:
            raise ValueError(f"category must be one of {VALID_CATEGORY}")
        if priority not in VALID_PRIORITY:
            raise ValueError(f"priority must be one of {VALID_PRIORITY}")

        conn = get_connection()
        cur = conn.execute(
            """
            INSERT INTO tickets (title, description, category, priority, status,
                                 requester, assigned_to, server_hostname, ad_sam, updated_at)
            VALUES (?, ?, ?, ?, 'Open', ?, ?, ?, ?, ?)
            """,
            (
                title,
                description,
                category,
                priority,
                requester,
                assigned_to,
                server_hostname,
                ad_sam,
                _now(),
            ),
        )
        ticket_id = cur.lastrowid
        conn.commit()
        conn.close()
        return self.get(ticket_id)  # type: ignore

    def list_tickets(self, status: str | None = None) -> list[dict]:
        conn = get_connection()
        if status:
            rows = conn.execute(
                "SELECT * FROM tickets WHERE status = ? ORDER BY id DESC", (status,)
            ).fetchall()
        else:
            rows = conn.execute("SELECT * FROM tickets ORDER BY id DESC").fetchall()
        conn.close()
        return [self._row_to_ticket(r) for r in rows]

    def get(self, ticket_id: int) -> dict | None:
        conn = get_connection()
        row = conn.execute("SELECT * FROM tickets WHERE id = ?", (ticket_id,)).fetchone()
        conn.close()
        return self._row_to_ticket(row) if row else None

    def update_status(self, ticket_id: int, status: str, note: str | None = None, author: str = "system") -> dict:
        if status not in VALID_STATUS:
            raise ValueError(f"status must be one of {VALID_STATUS}")
        conn = get_connection()
        conn.execute(
            "UPDATE tickets SET status = ?, updated_at = ? WHERE id = ?",
            (status, _now(), ticket_id),
        )
        if note:
            conn.execute(
                "INSERT INTO ticket_notes (ticket_id, author, note) VALUES (?, ?, ?)",
                (ticket_id, author, note),
            )
        conn.commit()
        conn.close()
        return self.get(ticket_id)  # type: ignore

    def dashboard(self) -> dict:
        conn = get_connection()
        total = conn.execute("SELECT COUNT(*) FROM tickets").fetchone()[0]
        open_count = conn.execute(
            "SELECT COUNT(*) FROM tickets WHERE status IN ('Open','In Progress')"
        ).fetchone()[0]
        critical = conn.execute(
            "SELECT COUNT(*) FROM tickets WHERE priority = 'Critical' AND status != 'Closed'"
        ).fetchone()[0]
        by_category = conn.execute(
            "SELECT category, COUNT(*) as c FROM tickets GROUP BY category"
        ).fetchall()
        conn.close()
        return {
            "total_tickets": total,
            "open_tickets": open_count,
            "critical_open": critical,
            "by_category": {r["category"]: r["c"] for r in by_category},
        }

    @staticmethod
    def _row_to_ticket(row) -> dict:
        return dict(row)


def _now() -> str:
    return datetime.now(timezone.utc).isoformat()
