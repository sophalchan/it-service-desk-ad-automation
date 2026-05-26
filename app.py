"""IT Service Desk API — tickets + mock Active Directory operations."""

from __future__ import annotations

from flask import Flask, jsonify, request

from src.ad_service import ActiveDirectoryService
from src.database import init_db, load_servers
from src.ticket_service import TicketService

app = Flask(__name__)
ad = ActiveDirectoryService()
tickets = TicketService()

init_db()


@app.get("/health")
def health():
    return jsonify({"status": "ok", "service": "it-service-desk-ad-automation"})


@app.get("/dashboard")
def dashboard():
    return jsonify(tickets.dashboard())


@app.get("/servers")
def servers():
    return jsonify(load_servers())


@app.get("/ad/users")
def ad_list_users():
    enabled = request.args.get("enabled_only", "false").lower() == "true"
    return jsonify(ad.list_users(enabled_only=enabled))


@app.post("/ad/users")
def ad_create_user():
    body = request.get_json(silent=True) or {}
    user = ad.create_user(
        sam=body["sam"],
        display_name=body["display_name"],
        email=body["email"],
        ou=body.get("ou", "OU=Users,DC=corp,DC=local"),
        groups=body.get("groups", ["Domain Users"]),
    )
    return jsonify(user), 201


@app.post("/ad/users/<sam>/disable")
def ad_disable_user(sam: str):
    return jsonify(ad.disable_user(sam))


@app.post("/ad/users/<sam>/groups")
def ad_add_group(sam: str):
    body = request.get_json(silent=True) or {}
    return jsonify(ad.add_to_group(sam, body["group"]))


@app.get("/tickets")
def ticket_list():
    status = request.args.get("status")
    return jsonify(tickets.list_tickets(status=status))


@app.post("/tickets")
def ticket_create():
    body = request.get_json(silent=True) or {}
    t = tickets.create(
        title=body["title"],
        description=body["description"],
        category=body["category"],
        priority=body["priority"],
        requester=body["requester"],
        server_hostname=body.get("server_hostname"),
        ad_sam=body.get("ad_sam"),
        assigned_to=body.get("assigned_to"),
    )
    return jsonify(t), 201


@app.patch("/tickets/<int:ticket_id>")
def ticket_update(ticket_id: int):
    body = request.get_json(silent=True) or {}
    t = tickets.update_status(
        ticket_id,
        body["status"],
        note=body.get("note"),
        author=body.get("author", "helpdesk"),
    )
    return jsonify(t)


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8091, debug=True)
