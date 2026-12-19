# Spending Tracker

[![Tests](https://github.com/HuttonNwork/Spending_tracker/actions/workflows/tests.yml/badge.svg)](https://github.com/HuttonNwork/Spending_tracker/actions/workflows/tests.yml)

A personal spending tracker built with Flask and PostgreSQL. You record transactions against merchants and tags (categories), filter and sort them, and set a monthly budget per tag to see where you're over or under.

I first built it as a solo project at CodeClan in April 2023. In 2026 I came back to it and reworked the data layer, which is described under [Revisiting the project in 2026](#revisiting-the-project-in-2026).

| Spending summary | Budgeting |
|---|---|
| ![Spending summary filtered and sorted by date](docs/screenshots/spending-summary.jpg) | ![Monthly budget per tag with over-budget rows highlighted](docs/screenshots/budgeting.jpg) |

## Features

- Add transactions with an amount, date, merchant and tag.
- Filter the spending summary by tag, merchant or both, and sort it by date. The total updates to match the filters.
- Manage merchants and tags. A merchant or tag that has transactions can't be deleted, but you can deactivate it so it stops appearing in new-transaction forms.
- Set a monthly budget per tag, then pick a month to see spent, budget and remaining for each tag. Over-budget tags are highlighted.

## Tech stack

- **Backend:** Python 3.11, Flask (with Blueprints)
- **Database:** PostgreSQL, using hand-written SQL through psycopg2 (no ORM)
- **Frontend:** server-rendered Jinja templates, CSS, Font Awesome icons
- **Testing:** pytest, with GitHub Actions running the suite against a real Postgres service

## Running it locally

You need Python 3.11+ and PostgreSQL.

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements-dev.txt

createdb spending_manager
psql -d spending_manager -f db/spending_manager.sql   # create the tables
python3 console.py                                    # optional: load example data

flask run   # settings come from .flaskenv; opens on http://localhost:4999
```

The app connects to the local `spending_manager` database by default. To use a different database, copy `.env.example` to `.env` and set `DATABASE_URL`.

## Running the tests

The tests drop and recreate every table, so they use a separate database:

```bash
createdb spending_manager_test
pytest
```

To point the tests at a different database, set `TEST_DATABASE_URL`. As a safety check, the suite refuses to run unless the database name contains `test`.

The tests cover:
- the repository layer against a real database (filters, sorting, totals, the monthly budget query, constraints)
- the Flask routes through Flask's test client (form validation, error messages, budget updates)
- the form-parsing helpers

## How it's structured

```
app.py                  Flask app; registers one Blueprint per area
controllers/            Routes: read the request, validate input, call repositories, render templates
repositories/           All SQL lives here; each function returns model objects or plain rows
models/                 Plain Python classes: Transaction, Merchant, Tag
db/run_sql.py           Opens a connection, runs one statement, commits or rolls back
db/spending_manager.sql Schema: merchants, tags, transactions, budgets
templates/, static/     Jinja templates and CSS
tests/                  pytest suite
```

Controllers never contain SQL, and repositories never deal with HTTP. This keeps each layer small and lets the repository tests run without a web server.

## Revisiting the project in 2026

The 2023 version worked, but it did most of its data processing in Python. Here's what I changed and why:

| 2023 | 2026 | Why |
|---|---|---|
| `SELECT *` from transactions, then a separate query for each row's merchant and tag | One query that `JOIN`s merchants and tags | Avoids the "N+1 queries" problem: 1 query instead of 1 + 2 per transaction |
| Sorting, filtering and totals done with Python loops | `ORDER BY`, `WHERE` and `SUM` in SQL | The database does this better, and the filtered list and its total come from the same conditions |
| Filtering required both a tag *and* a merchant | Either, both or neither, using bookmarkable `GET` parameters; sorting keeps the current filter | Fixed a bug where submitting without both choices caused an error |
| `run_sql` caught every exception and returned an empty list | Errors are raised; the connection rolls back automatically | Failures had looked like "no data". Now, for example, deleting a merchant that's in use shows a clear message |
| `DECIMAL(6,2)` amounts; nullable names and dates | `NUMERIC(10,2)`, `NOT NULL`, `UNIQUE` names, `CHECK (amount >= 0)`, indexes on foreign keys and dates | The old column couldn't store more than £9,999.99, and the database now enforces rules the app relied on |
| Budget page was a placeholder form | Per-tag monthly budgets in their own table, updated with `INSERT ... ON CONFLICT`, and reported with a `LEFT JOIN ... GROUP BY` | A finished feature instead of an unfinished one |
| No tests | A pytest suite, run by GitHub Actions on every push | |

One detail I like is in the budget query: the month condition goes in the `LEFT JOIN`'s `ON` clause, not in `WHERE`. Putting it in `WHERE` would quietly drop tags with no spending that month, which are exactly the ones you'd want to see.

## What I'd do next

- Move the repeated navigation bar into `base.html`.
- Add editing and deleting of transactions.
- Use database migrations (e.g. Alembic or plain numbered SQL files) instead of a drop-and-recreate schema.
- Add charts of spending by tag over time.
- Deploy it (Render for the app, Neon for Postgres).
