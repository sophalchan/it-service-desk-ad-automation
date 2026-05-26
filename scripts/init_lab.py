#!/usr/bin/env python3
"""Initialize database and seed sample tickets."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.database import init_db
from src.ticket_service import TicketService

init_db()
svc = TicketService()

samples = [
    {
        "title": "New hire AD account — Engineering",
        "description": "Create AD account for contractor starting Monday. Needs VPN and Engineering security group.",
        "category": "Active Directory",
        "priority": "Medium",
        "requester": "hr@corp.local",
        "server_hostname": "SRV-DC01",
        "ad_sam": "contractor01",
        "assigned_to": "helpdesk",
    },
    {
        "title": "SRV-APP01 high CPU alert",
        "description": "Monitoring alert: sustained CPU > 90% for 15 minutes. Check app pool and scheduled tasks.",
        "category": "Server",
        "priority": "High",
        "requester": "monitoring@corp.local",
        "server_hostname": "SRV-APP01",
        "assigned_to": "server-ops",
    },
    {
        "title": "Disable AD account — terminated employee",
        "description": "Disable SAM account and revoke VPN per HR offboarding ticket #4421.",
        "category": "Active Directory",
        "priority": "Critical",
        "requester": "hr@corp.local",
        "server_hostname": "SRV-DC01",
        "ad_sam": "temp_user",
        "assigned_to": "helpdesk",
    },
]

for s in samples:
    svc.create(**s)

print(f"Lab initialized with {len(samples)} sample tickets.")
