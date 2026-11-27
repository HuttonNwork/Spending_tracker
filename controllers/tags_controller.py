from flask import Blueprint, flash, redirect, render_template, request
from psycopg2 import errors

import repositories.tag_repository as tag_repository
from controllers.form_helpers import parse_bool
from models.tag import Tag

tags_blueprint = Blueprint("tags", __name__)


# INDEX
@tags_blueprint.route("/tags")
def tags():
    tags = tag_repository.select_all()
    return render_template("tag/index.html", tags=tags)


# NEW
@tags_blueprint.route("/tags/new")
def new_tag():
    return render_template("tag/new.html")


# CREATE
@tags_blueprint.route("/tags", methods=["POST"])
def create_tag():
    name = request.form.get("name", "").strip()
    if not name:
        flash("Enter a tag name.", "error")
        return redirect("/tags/new")
    tag = Tag(name, parse_bool(request.form.get("activated_tag", "true")))
    try:
        tag_repository.save(tag)
    except errors.UniqueViolation:
        flash(f"A tag called {name} already exists.", "error")
        return redirect("/tags/new")
    return redirect("/tags")


# DELETE
@tags_blueprint.route("/tags/<int:id>/delete", methods=["POST"])
def delete_tag(id):
    try:
        tag_repository.delete(id)
    except errors.ForeignKeyViolation:
        # The database refuses to delete a tag that transactions still point at.
        flash("That tag has transactions, so it can't be deleted. Deactivate it instead.", "error")
    return redirect("/tags")


# EDIT
@tags_blueprint.route("/tags/<int:id>/edit")
def edit_tag(id):
    tag = tag_repository.select(id)
    if tag is None:
        flash("That tag no longer exists.", "error")
        return redirect("/tags")
    return render_template("tag/edit.html", tag=tag)


# UPDATE
@tags_blueprint.route("/tags/<int:id>", methods=["POST"])
def update_tag(id):
    name = request.form.get("name", "").strip()
    if not name:
        flash("Enter a tag name.", "error")
        return redirect(f"/tags/{id}/edit")
    tag = Tag(name, parse_bool(request.form.get("activated_tag", "true")), id)
    try:
        tag_repository.update(tag)
    except errors.UniqueViolation:
        flash(f"A tag called {name} already exists.", "error")
        return redirect(f"/tags/{id}/edit")
    return redirect("/tags")
