"""Invoice utilities for LedgerLite."""

import shlex
import subprocess

from .db import get_db


def find_invoices(owner_id: int, customer: str):
    return get_db().execute(
        "SELECT id, customer FROM invoices WHERE owner_id = ? AND customer LIKE ?",
        (owner_id, f"%{customer}%"),
    ).fetchall()


def disk_usage(path: str) -> str:
    return subprocess.check_output(["du", "-sh", shlex.quote(path)]).decode()


def label_is_clean(label: str) -> bool:
    return label.isalnum() and len(label) <= 32
