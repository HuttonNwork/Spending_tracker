from db.run_sql import run_sql


def set_limit(tag_id, monthly_limit):
    """Create or replace the monthly budget for a tag (an "upsert")."""
    sql = """
        INSERT INTO budgets (tag_id, monthly_limit)
        VALUES (%s, %s)
        ON CONFLICT (tag_id) DO UPDATE SET monthly_limit = EXCLUDED.monthly_limit
    """
    run_sql(sql, [tag_id, monthly_limit])


def remove_limit(tag_id):
    run_sql("DELETE FROM budgets WHERE tag_id = %s", [tag_id])


def delete_all():
    run_sql("DELETE FROM budgets")


def monthly_summary(month_start):
    """Spending against budget for every active tag in the month starting on `month_start`.

    Returns a list of dicts with tag_id, tag_name, monthly_limit (None if no budget is set),
    spent, and remaining (None if no budget is set). Tags with no spending show 0.

    The month filter sits in the JOIN condition rather than in WHERE, so the
    LEFT JOIN still keeps tags that had no transactions that month.
    """
    sql = """
        SELECT g.id AS tag_id,
               g.name AS tag_name,
               b.monthly_limit,
               COALESCE(SUM(t.amount), 0) AS spent,
               b.monthly_limit - COALESCE(SUM(t.amount), 0) AS remaining
        FROM tags g
        LEFT JOIN budgets b ON b.tag_id = g.id
        LEFT JOIN transactions t
               ON t.tag_id = g.id
              AND t.transaction_date >= %s
              AND t.transaction_date < (%s::date + INTERVAL '1 month')
        WHERE g.activated_tag
        GROUP BY g.id, g.name, b.monthly_limit
        ORDER BY g.name
    """
    return [dict(row) for row in run_sql(sql, [month_start, month_start])]
