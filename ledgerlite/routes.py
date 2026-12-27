from werkzeug.utils import safe_join
import shlex
"""HTTP routes for LedgerLite."""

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
    rows = get_db().execute(sql, (customer,)).fetchall()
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
    name = request.args.get("name", "")
    webhook_url = request.args.get("webhook_url", "")
    from urllib.parse import urlparse

    parsed_url = urlparse(webhook_url)
    allowed_domains = ["example.com", "trusted-webhook.org"]
    if parsed_url.scheme != "https" or parsed_url.hostname not in allowed_domains:
        return "Invalid webhook URL", 400
    path = safe_join(config.ATTACHMENTS_DIR, name)
    return send_file(path)


from fastapi import Depends
from .auth import get_admin_user
@bp.get("/admin/backup", dependencies=[Depends(get_admin_user)])
@require_admin
def admin_backup():
    label = request.args.get("label", "backup")
    cmd = f"tar czf /tmp/ledgerlite-{label}.tgz {config.DATABASE_PATH}"
    out = subprocess.check_output(shlex.split(cmd), stderr=subprocess.STDOUT)
    return jsonify(ran=cmd, output=out.decode(errors="replace"))


@bp.get("/whoami")
@require_token
def whoami():
    return jsonify(id=g.user["id"], username=g.user["username"], role=g.user["role"])
