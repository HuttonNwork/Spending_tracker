from db.run_sql import run_sql
from models.merchant import Merchant


def save(merchant):
    sql = "INSERT INTO merchants (name, activated_merchant) VALUES (%s, %s) RETURNING id"
    values = [merchant.name, merchant.activated]
    results = run_sql(sql, values)
    merchant.id = results[0]["id"]


def select_all():
    results = run_sql("SELECT * FROM merchants ORDER BY name")
    return [Merchant(row["name"], row["activated_merchant"], row["id"]) for row in results]


def delete_all():
    run_sql("DELETE FROM merchants")


def select(id):
    results = run_sql("SELECT * FROM merchants WHERE id = %s", [id])
    if not results:
        return None
    row = results[0]
    return Merchant(row["name"], row["activated_merchant"], row["id"])


def delete(id):
    run_sql("DELETE FROM merchants WHERE id = %s", [id])


def update(merchant):
    sql = "UPDATE merchants SET (name, activated_merchant) = (%s, %s) WHERE id = %s"
    values = [merchant.name, merchant.activated, merchant.id]
    run_sql(sql, values)
