import datetime

from flask import Blueprint, flash, redirect, render_template, request

import repositories.merchant_repository as merchant_repository
import repositories.tag_repository as tag_repository
import repositories.transaction_repository as transaction_repository
from controllers.form_helpers import parse_money, parse_optional_int
from models.transaction import Transaction

transactions_blueprint = Blueprint("spending_summary", __name__)


# INDEX: filters and sort order are query parameters, so a filtered view can be bookmarked
# and sorting keeps the current filters.
@transactions_blueprint.route("/spending_summary")
def transactions():
    tag_id = parse_optional_int(request.args.get("tag_id"))
    merchant_id = parse_optional_int(request.args.get("merchant_id"))
    sort = request.args.get("sort", "desc")
    if sort not in transaction_repository.SORT_ORDERS:
        sort = "desc"

    return render_template(
        "transaction/index.html",
        transactions=transaction_repository.select_all(tag_id, merchant_id, sort),
        total=transaction_repository.total(tag_id, merchant_id),
        tags=tag_repository.select_all(),
        merchants=merchant_repository.select_all(),
        selected_tag_id=tag_id,
        selected_merchant_id=merchant_id,
        sort=sort,
    )


# NEW
@transactions_blueprint.route("/spending_summary/new")
def new_transaction():
    tags = [tag for tag in tag_repository.select_all() if tag.activated]
    merchants = [merchant for merchant in merchant_repository.select_all() if merchant.activated]
    return render_template("transaction/new.html", merchants=merchants, tags=tags)


# CREATE
@transactions_blueprint.route("/spending_summary", methods=["POST"])
def create_transaction():
    errors = []

    amount = parse_money(request.form.get("amount", ""))
    if amount is None:
        errors.append("Enter an amount of 0 or more, with at most 2 decimal places.")

    merchant_id = parse_optional_int(request.form.get("merchant_id"))
    merchant = merchant_repository.select(merchant_id) if merchant_id is not None else None
    if merchant is None:
        errors.append("Choose a merchant.")

    tag_id = parse_optional_int(request.form.get("tag_id"))
    tag = tag_repository.select(tag_id) if tag_id is not None else None
    if tag is None:
        errors.append("Choose a tag.")

    try:
        date = datetime.date.fromisoformat(request.form.get("transaction_date", ""))
    except ValueError:
        errors.append("Choose a date.")

    if errors:
        for error in errors:
            flash(error, "error")
        return redirect("/spending_summary/new")

    transaction_repository.save(Transaction(amount, merchant, tag, date))
    return redirect("/spending_summary")
