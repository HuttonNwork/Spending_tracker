import os
import pathlib
from datetime import date

import psycopg2
import pytest

# Tests drop and recreate every table, so they get their own database.
TEST_DATABASE_URL = os.environ.get("TEST_DATABASE_URL", "dbname=spending_manager_test")
os.environ["DATABASE_URL"] = TEST_DATABASE_URL

SCHEMA = (pathlib.Path(__file__).parent.parent / "db" / "spending_manager.sql").read_text()


def _database_name(url):
    return psycopg2.extensions.parse_dsn(url).get("dbname", "")


@pytest.fixture(autouse=True)
def fresh_schema(request):
    """Give every database test empty tables. Tests marked `no_db` skip this."""
    if request.node.get_closest_marker("no_db"):
        yield
        return
    if "test" not in _database_name(TEST_DATABASE_URL):
        pytest.exit(f"Refusing to wipe {TEST_DATABASE_URL!r}: the database name must contain 'test'.")
    from db.run_sql import run_sql

    run_sql(SCHEMA)
    yield


@pytest.fixture
def client():
    from app import app

    app.config.update(TESTING=True)
    with app.test_client() as client:
        yield client


@pytest.fixture
def sample_data():
    """A small, known data set: two tags, two merchants, four transactions over two months."""
    import repositories.merchant_repository as merchant_repository
    import repositories.tag_repository as tag_repository
    import repositories.transaction_repository as transaction_repository
    from models.merchant import Merchant
    from models.tag import Tag
    from models.transaction import Transaction

    tesco = Merchant("Tesco")
    deliveroo = Merchant("Deliveroo")
    for merchant in (tesco, deliveroo):
        merchant_repository.save(merchant)

    groceries = Tag("Groceries")
    take_aways = Tag("Take Aways")
    for tag in (groceries, take_aways):
        tag_repository.save(tag)

    transactions = [
        Transaction("50.00", tesco, groceries, date(2023, 3, 6)),
        Transaction("14.80", deliveroo, take_aways, date(2023, 3, 15)),
        Transaction("62.10", tesco, groceries, date(2023, 4, 8)),
        Transaction("27.60", deliveroo, take_aways, date(2023, 4, 14)),
    ]
    for transaction in transactions:
        transaction_repository.save(transaction)

    return {
        "tesco": tesco,
        "deliveroo": deliveroo,
        "groceries": groceries,
        "take_aways": take_aways,
        "transactions": transactions,
    }
