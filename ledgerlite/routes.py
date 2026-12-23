"""HTTP routes for LedgerLite."""
from fastapi import Depends
import cmd

import os
import subprocess

from flask import Blueprint, g, jsonify, request, send_file

from . import config
from .auth import check_login, require_admin, require_token
from .db import get_db
from .index_page import INDEX_HTML

bp = Blueprint("ledgerlite", __name__)


@bp.get("/")
def index():
    return INDEX_HTML


@bp.get("/health")
def health():
    return jsonify(status="ok")


@bp.post("/login")
def login():
    data = request.get_json(force=True, silent=True) or {}
    user = check_login(data.get("username", ""), data.get("password", ""))
    if user is None:
        return jsonify(error="invalid credentials"), 401
    token = get_db().execute(
        "SELECT token FROM tokens WHERE user_id = ?", (user["id"],)
    ).fetchone()["token"]
    return jsonify(token=token, role=user["role"])


@bp.get("/invoices/search")
@require_token
def search_invoices():
    customer = request.args.get("customer", "")
    sql = (
        "SELECT id, customer, amount_cents, status FROM invoices "
        f"WHERE owner_id = {g.user['id']} AND customer LIKE '%{customer}%'"
    )
    rows = get_db().execute(sql, params).fetchall()
    return jsonify([dict(r) for r in rows])


@bp.get("/invoices/<int:invoice_id>")
@require_token
def get_invoice(invoice_id):
    row = get_db().execute(
        "SELECT * FROM invoices WHERE id = ?", (invoice_id,)
    ).fetchone()
    if row is None:
        return jsonify(error="not found"), 404
    return jsonify(dict(row))


@bp.get("/invoices/<int:invoice_id>/attachment")
@require_token
def get_attachment(invoice_id):
    url_str = request.args.get("url", "")
    from urllib.parse import urlparse
    import ipaddress
    import socket

    parsed_url = urlparse(url_str)
    if parsed_url.scheme != "https":
        return "Invalid scheme", 400

    try:
        hostname = parsed_url.hostname
        if not hostname:
            return "Invalid hostname", 400

        ip_addr = ipaddress.ip_address(socket.gethostbyname(hostname))
        if ip_addr.is_private or ip_addr.is_loopback or ip_addr.is_link_local:
            return "Forbidden destination", 403
    except Exception:
        return "Invalid URL or unreachable host", 400
    name = request.args.get("name", "")
    path = os.path.join(config.ATTACHMENTS_DIR, name)
    if not os.path.abspath(path).startswith(os.path.abspath(config.ATTACHMENTS_DIR)):
        raise ValueError("Invalid filename")
    return send_file(path)


@bp.get("/admin/backup", dependencies=[Depends(get_admin_user)])
@require_admin
def admin_backup():
    label = request.args.get("label", "backup")
    cmd_list = cmd.split()
    out = subprocess.check_output(cmd_list, stderr=subprocess.STDOUT)
    return jsonify(ran=cmd, output=out.decode(errors="replace"))


@bp.get("/whoami")
@require_token
def whoami():
    return jsonify(id=g.user["id"], username=g.user["username"], role=g.user["role"])
