from flask import Blueprint, flash, redirect, render_template, request
from psycopg2 import errors

import repositories.merchant_repository as merchant_repository
from controllers.form_helpers import parse_bool
from models.merchant import Merchant

merchants_blueprint = Blueprint("merchants", __name__)


# INDEX
@merchants_blueprint.route("/merchants")
def merchants():
    merchants = merchant_repository.select_all()
    return render_template("merchant/index.html", merchants=merchants)


# NEW
@merchants_blueprint.route("/merchants/new")
def new_merchant():
    return render_template("merchant/new.html")


# CREATE
@merchants_blueprint.route("/merchants", methods=["POST"])
def create_merchant():
    name = request.form.get("name", "").strip()
    if not name:
        flash("Enter a merchant name.", "error")
        return redirect("/merchants/new")
    merchant = Merchant(name, parse_bool(request.form.get("activated_merchant", "true")))
    try:
        merchant_repository.save(merchant)
    except errors.UniqueViolation:
        flash(f"A merchant called {name} already exists.", "error")
        return redirect("/merchants/new")
    return redirect("/merchants")


# DELETE
@merchants_blueprint.route("/merchants/<int:id>/delete", methods=["POST"])
def delete_merchant(id):
    try:
        merchant_repository.delete(id)
    except errors.ForeignKeyViolation:
        # The database refuses to delete a merchant that transactions still point at.
        flash("That merchant has transactions, so it can't be deleted. Deactivate it instead.", "error")
    return redirect("/merchants")


# EDIT
@merchants_blueprint.route("/merchants/<int:id>/edit")
def edit_merchant(id):
    merchant = merchant_repository.select(id)
    if merchant is None:
        flash("That merchant no longer exists.", "error")
        return redirect("/merchants")
    return render_template("merchant/edit.html", merchant=merchant)


# UPDATE
@merchants_blueprint.route("/merchants/<int:id>", methods=["POST"])
def update_merchant(id):
    name = request.form.get("name", "").strip()
    if not name:
        flash("Enter a merchant name.", "error")
        return redirect(f"/merchants/{id}/edit")
    merchant = Merchant(name, parse_bool(request.form.get("activated_merchant", "true")), id)
    try:
        merchant_repository.update(merchant)
    except errors.UniqueViolation:
        flash(f"A merchant called {name} already exists.", "error")
        return redirect(f"/merchants/{id}/edit")
    return redirect("/merchants")
