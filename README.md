# LedgerLite

A small invoice API built with Flask and SQLite.

## Layout

```
ledgerlite/
  config.py     # configuration
  db.py         # schema, seed data and database helpers
  auth.py       # token authentication
  routes.py     # HTTP routes
  invoice_utils.py  # invoice utilities
manage.py       # initdb / run
tests/          # functional tests
```

## Run it

```bash
python3 -m venv .venv && . .venv/bin/activate
pip install -r requirements.txt
python manage.py initdb
pytest -q
python manage.py run # http://127.0.0.1:5001
```

Seeded logins: `alice/alice-password-1`, `bob/bob-password-2`,
`admin/Sup3rAdmin!`. `POST /login` returns a bearer token.
