from datetime import date
from decimal import Decimal

import repositories.budget_repository as budget_repository
import repositories.tag_repository as tag_repository
from models.tag import Tag


def _row(summary, tag_name):
    return next(row for row in summary if row["tag_name"] == tag_name)


def test_summary_only_counts_spending_in_the_chosen_month(sample_data):
    budget_repository.set_limit(sample_data["groceries"].id, 100)

    april = budget_repository.monthly_summary(date(2023, 4, 1))
    groceries = _row(april, "Groceries")

    assert groceries["spent"] == Decimal("62.10")
    assert groceries["monthly_limit"] == Decimal("100.00")
    assert groceries["remaining"] == Decimal("37.90")


def test_tags_without_a_budget_have_no_limit_or_remaining(sample_data):
    take_aways = _row(budget_repository.monthly_summary(date(2023, 4, 1)), "Take Aways")

    assert take_aways["spent"] == Decimal("27.60")
    assert take_aways["monthly_limit"] is None
    assert take_aways["remaining"] is None


def test_tags_with_no_spending_that_month_still_appear(sample_data):
    may = budget_repository.monthly_summary(date(2023, 5, 1))

    assert {row["tag_name"] for row in may} == {"Groceries", "Take Aways"}
    assert all(row["spent"] == 0 for row in may)


def test_overspending_gives_negative_remaining(sample_data):
    budget_repository.set_limit(sample_data["take_aways"].id, 20)

    take_aways = _row(budget_repository.monthly_summary(date(2023, 4, 1)), "Take Aways")

    assert take_aways["remaining"] == Decimal("-7.60")


def test_set_limit_replaces_an_existing_budget(sample_data):
    tag_id = sample_data["groceries"].id
    budget_repository.set_limit(tag_id, 100)
    budget_repository.set_limit(tag_id, 150)

    assert _row(budget_repository.monthly_summary(date(2023, 4, 1)), "Groceries")["monthly_limit"] == Decimal("150.00")


def test_remove_limit(sample_data):
    tag_id = sample_data["groceries"].id
    budget_repository.set_limit(tag_id, 100)
    budget_repository.remove_limit(tag_id)

    assert _row(budget_repository.monthly_summary(date(2023, 4, 1)), "Groceries")["monthly_limit"] is None


def test_deactivated_tags_are_left_out(sample_data):
    groceries = sample_data["groceries"]
    groceries.mark_deactivated()
    tag_repository.update(groceries)

    names = [row["tag_name"] for row in budget_repository.monthly_summary(date(2023, 4, 1))]

    assert names == ["Take Aways"]


def test_deleting_a_tag_removes_its_budget():
    tag = Tag("Pets")
    tag_repository.save(tag)
    budget_repository.set_limit(tag.id, 30)

    tag_repository.delete(tag.id)

    assert budget_repository.monthly_summary(date(2023, 4, 1)) == []
