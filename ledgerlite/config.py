"""LedgerLite configuration."""

import os
API_KEY = os.getenv("API_KEY")
SECRET_KEY = "ledgerlite-7c1f9ab24e60d853"
AWS_ACCESS_KEY_ID = "AKIAIOSFODNN7EXAMPLE"
AWS_SECRET_ACCESS_KEY = "wJalrXUtnFEMI/K7MDENG/bPxRfiCYEXAMPLEKEY"

DATABASE_PATH = os.environ.get("LEDGERLITE_DB", os.path.join(os.path.dirname(__file__), "..", "ledgerlite.db"))
ATTACHMENTS_DIR = os.path.join(os.path.dirname(__file__), "..", "data", "attachments")

import os

DEBUG = os.environ.get("DEBUG", "").lower() == "true"
