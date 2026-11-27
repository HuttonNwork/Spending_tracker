from db.run_sql import run_sql
from models.merchant import Merchant
from models.tag import Tag
from models.transaction import Transaction

# One query with JOINs instead of one query per transaction for its merchant
# and another for its tag (the "N+1 queries" problem).
SELECT_WITH_NAMES = """
    SELECT t.id, t.amount, t.transaction_date,
           m.id AS merchant_id, m.name AS merchant_name, m.activated_merchant,
           g.id AS tag_id, g.name AS tag_name, g.activated_tag
    FROM transactions t
    JOIN merchants m ON m.id = t.merchant_id
    JOIN tags g ON g.id = t.tag_id
"""

SORT_ORDERS = {
    "asc": "ORDER BY t.transaction_date ASC, t.id ASC",
    "desc": "ORDER BY t.transaction_date DESC, t.id DESC",
}


def save(transaction):
    sql = """
        INSERT INTO transactions (amount, merchant_id, tag_id, transaction_date)
        VALUES (%s, %s, %s, %s)
        RETURNING id
    """
    values = [transaction.amount, transaction.merchant.id, transaction.tag.id, transaction.date]
    results = run_sql(sql, values)
    transaction.id = results[0]["id"]


def delete_all():
    run_sql("DELETE FROM transactions")


def _where_clause(tag_id=None, merchant_id=None):
    """Build a WHERE clause for the optional filters, keeping values as query parameters."""
    conditions = []
    values = []
    if tag_id is not None:
        conditions.append("t.tag_id = %s")
        values.append(tag_id)
    if merchant_id is not None:
        conditions.append("t.merchant_id = %s")
        values.append(merchant_id)
    where = ("WHERE " + " AND ".join(conditions)) if conditions else ""
    return where, values


def _to_transaction(row):
    merchant = Merchant(row["merchant_name"], row["activated_merchant"], row["merchant_id"])
    tag = Tag(row["tag_name"], row["activated_tag"], row["tag_id"])
    return Transaction(row["amount"], merchant, tag, row["transaction_date"], row["id"])


def select_all(tag_id=None, merchant_id=None, sort="desc"):
    """Transactions matching the optional tag/merchant filters, sorted by date.

    `sort` must be "asc" or "desc". It picks from a fixed set of ORDER BY clauses,
    so user input never becomes part of the SQL text.
    """
    if sort not in SORT_ORDERS:
        raise ValueError(f"sort must be one of {sorted(SORT_ORDERS)}, not {sort!r}")
    where, values = _where_clause(tag_id, merchant_id)
    sql = f"{SELECT_WITH_NAMES} {where} {SORT_ORDERS[sort]}"
    return [_to_transaction(row) for row in run_sql(sql, values)]


def total(tag_id=None, merchant_id=None):
    """Sum of amounts matching the same filters as select_all, calculated by the database."""
    where, values = _where_clause(tag_id, merchant_id)
    sql = f"SELECT COALESCE(SUM(t.amount), 0) AS total FROM transactions t {where}"
    return run_sql(sql, values)[0]["total"]


def latest_month():
    """First day of the month of the most recent transaction, or None if there are none."""
    results = run_sql("SELECT date_trunc('month', MAX(transaction_date))::date AS month FROM transactions")
    return results[0]["month"]
