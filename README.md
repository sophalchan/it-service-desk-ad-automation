# IT Service Desk & Active Directory Automation Lab

Hands-on **IT operations** project combining **help desk ticketing** for **Windows servers** with **Active Directory** user lifecycle tasks—create accounts, group membership, disable on offboarding—linked to tracked tickets.

## Features

- **Ticketing:** priority, status workflow, server hostname, AD-linked requests  
- **Mock Active Directory:** SQLite-backed directory (maps to real `New-ADUser`, `Disable-ADAccount`)  
- **Server inventory:** JSON catalog of DC, file, and app servers  
- **Flask REST API** + CLI scripts  
- **PowerShell samples** for production Windows AD  

## Quick start

```bash
cd projects/it-service-desk-ad-automation
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python scripts/init_lab.py
python app.py
```

```bash
curl http://localhost:8091/dashboard
curl http://localhost:8091/tickets
curl http://localhost:8091/ad/users
```

**Author:** Sophal Chan
