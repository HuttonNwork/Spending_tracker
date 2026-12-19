from datetime import date
from decimal import Decimal

import psycopg2
import pytest

import repositories.merchant_repository as merchant_repository
import repositories.transaction_repository as transaction_repository
from models.transaction import Transaction


def test_select_all_returns_transactions_with_merchant_and_tag_names(sample_data):
    transactions = transaction_repository.select_all()

    assert len(transactions) == 4
    latest = transactions[0]
    assert latest.merchant.name == "Deliveroo"
    assert latest.tag.name == "Take Aways"
    assert latest.amount == Decimal("27.60")


def test_select_all_sorts_by_date(sample_data):
    ascending = [t.date for t in transaction_repository.select_all(sort="asc")]
    descending = [t.date for t in transaction_repository.select_all(sort="desc")]

    assert ascending == sorted(ascending)
    assert descending == sorted(descending, reverse=True)


def test_select_all_rejects_unknown_sort_order(sample_data):
    with pytest.raises(ValueError):
        transaction_repository.select_all(sort="amount; DROP TABLE transactions")


def test_filters_can_be_used_alone_or_together(sample_data):
    groceries = sample_data["groceries"].id
    tesco = sample_data["tesco"].id
    deliveroo = sample_data["deliveroo"].id

    assert len(transaction_repository.select_all(tag_id=groceries)) == 2
    assert len(transaction_repository.select_all(merchant_id=deliveroo)) == 2
    assert len(transaction_repository.select_all(tag_id=groceries, merchant_id=tesco)) == 2
    assert transaction_repository.select_all(tag_id=groceries, merchant_id=deliveroo) == []


def test_total_matches_the_filters(sample_data):
    assert transaction_repository.total() == Decimal("154.50")
    assert transaction_repository.total(tag_id=sample_data["groceries"].id) == Decimal("112.10")


def test_total_is_zero_when_nothing_matches():
    assert transaction_repository.total() == Decimal("0")


def test_amounts_above_9999_are_stored(sample_data):
    # The original DECIMAL(6,2) column couldn't hold this.
    big = Transaction("25000.00", sample_data["tesco"], sample_data["groceries"], date(2023, 5, 1))
    transaction_repository.save(big)

    assert transaction_repository.total(tag_id=sample_data["groceries"].id) == Decimal("25112.10")


def test_database_errors_are_raised_not_hidden(sample_data):
    # Deleting a merchant that transactions point at must fail loudly.
    with pytest.raises(psycopg2.errors.ForeignKeyViolation):
        merchant_repository.delete(sample_data["tesco"].id)
    assert merchant_repository.select(sample_data["tesco"].id) is not None


def test_latest_month(sample_data):
    assert transaction_repository.latest_month() == date(2023, 4, 1)


def test_latest_month_is_none_without_transactions():
    assert transaction_repository.latest_month() is None
