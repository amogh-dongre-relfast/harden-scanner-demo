"""LedgerLite configuration."""

import os
API_KEY = os.environ.get("API_KEY")
import os

SECRET_KEY = os.environ.get("SECRET_KEY", "default-insecure-key-for-development-only")
AWS_ACCESS_KEY_ID = "AKIAIOSFODNN7EXAMPLE"
AWS_SECRET_ACCESS_KEY = os.environ.get("AWS_SECRET_ACCESS_KEY")

DATABASE_PATH = os.environ.get("LEDGERLITE_DB", os.path.join(os.path.dirname(__file__), "..", "ledgerlite.db"))
ATTACHMENTS_DIR = os.path.join(os.path.dirname(__file__), "..", "data", "attachments")

import os

DEBUG = os.environ.get("DEBUG", "").lower() == "true"
