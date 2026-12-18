import datetime

from flask import Blueprint, flash, redirect, render_template, request

import repositories.budget_repository as budget_repository
import repositories.tag_repository as tag_repository
import repositories.transaction_repository as transaction_repository
from controllers.form_helpers import parse_money

budget_blueprint = Blueprint("budget", __name__)


def _parse_month(value):
    """Turn "YYYY-MM" (what <input type="month"> sends) into the first day of that month."""
    try:
        return datetime.datetime.strptime(value or "", "%Y-%m").date()
    except ValueError:
        return None


def _default_month():
    """The month of the latest transaction, so the page isn't empty for old data; else this month."""
    return transaction_repository.latest_month() or datetime.date.today().replace(day=1)


# INDEX
@budget_blueprint.route("/budgeting")
def budget():
    month = _parse_month(request.args.get("month")) or _default_month()
    rows = budget_repository.monthly_summary(month)
    budgeted = [row for row in rows if row["monthly_limit"] is not None]
    return render_template(
        "budget/index.html",
        month=month,
        rows=rows,
        total_limit=sum(row["monthly_limit"] for row in budgeted),
        total_spent_budgeted=sum(row["spent"] for row in budgeted),
    )


# UPDATE one tag's monthly limit. A blank value removes the budget.
@budget_blueprint.route("/budgeting/<int:tag_id>", methods=["POST"])
def set_budget(tag_id):
    month = request.form.get("month", "")
    back = f"/budgeting?month={month}" if _parse_month(month) else "/budgeting"

    tag = tag_repository.select(tag_id)
    if tag is None:
        flash("That tag no longer exists.", "error")
        return redirect(back)

    raw_limit = request.form.get("monthly_limit", "").strip()
    if raw_limit == "":
        budget_repository.remove_limit(tag_id)
        flash(f"Removed the budget for {tag.name}.", "info")
        return redirect(back)

    limit = parse_money(raw_limit)
    if limit is None:
        flash("Enter a budget of 0 or more, with at most 2 decimal places.", "error")
        return redirect(back)

    budget_repository.set_limit(tag_id, limit)
    flash(f"Set the monthly budget for {tag.name} to £{limit:.2f}.", "info")
    return redirect(back)
