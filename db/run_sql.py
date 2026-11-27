import os

import psycopg2
import psycopg2.extras

DEFAULT_DATABASE_URL = "dbname=spending_manager"


def database_url():
    """Connection string, read from the environment so tests and deployments can point elsewhere."""
    return os.environ.get("DATABASE_URL", DEFAULT_DATABASE_URL)


def run_sql(sql, values=None):
    """Run one statement and return its rows (an empty list if it returns none).

    The connection's context manager commits on success and rolls back on error.
    Errors are deliberately not caught here: the caller decides how to handle them,
    instead of getting an empty list that looks like "no data".
    """
    conn = psycopg2.connect(database_url())
    try:
        with conn:
            with conn.cursor(cursor_factory=psycopg2.extras.DictCursor) as cur:
                cur.execute(sql, values)
                # INSERT ... RETURNING and SELECT have a result set; DELETE and UPDATE don't.
                return cur.fetchall() if cur.description is not None else []
    finally:
        conn.close()
