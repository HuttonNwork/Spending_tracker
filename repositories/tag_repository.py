from db.run_sql import run_sql
from models.tag import Tag


def save(tag):
    sql = "INSERT INTO tags (name, activated_tag) VALUES (%s, %s) RETURNING id"
    values = [tag.name, tag.activated]
    results = run_sql(sql, values)
    tag.id = results[0]["id"]


def select_all():
    results = run_sql("SELECT * FROM tags ORDER BY name")
    return [Tag(row["name"], row["activated_tag"], row["id"]) for row in results]


def delete_all():
    run_sql("DELETE FROM tags")


def select(id):
    results = run_sql("SELECT * FROM tags WHERE id = %s", [id])
    if not results:
        return None
    row = results[0]
    return Tag(row["name"], row["activated_tag"], row["id"])


def delete(id):
    run_sql("DELETE FROM tags WHERE id = %s", [id])


def update(tag):
    sql = "UPDATE tags SET (name, activated_tag) = (%s, %s) WHERE id = %s"
    values = [tag.name, tag.activated, tag.id]
    run_sql(sql, values)
