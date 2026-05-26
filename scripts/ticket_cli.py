#!/usr/bin/env python3
import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.database import init_db
from src.ticket_service import TicketService

init_db()
svc = TicketService()


def main():
    p = argparse.ArgumentParser(description="IT ticketing CLI")
    sub = p.add_subparsers(dest="cmd", required=True)

    sub.add_parser("list")
    c = sub.add_parser("create")
    c.add_argument("--title", required=True)
    c.add_argument("--desc", required=True)
    c.add_argument("--category", default="Server")
    c.add_argument("--priority", default="Medium")
    c.add_argument("--requester", required=True)
    c.add_argument("--server", default=None)

    args = p.parse_args()
    if args.cmd == "list":
        for t in svc.list_tickets():
            print(f"#{t['id']} [{t['priority']}] {t['status']} — {t['title']}")
    elif args.cmd == "create":
        t = svc.create(
            title=args.title,
            description=args.desc,
            category=args.category,
            priority=args.priority,
            requester=args.requester,
            server_hostname=args.server,
        )
        print(json.dumps(t, indent=2))


if __name__ == "__main__":
    main()
