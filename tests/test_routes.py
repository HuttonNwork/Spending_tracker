from datetime import date

import repositories.budget_repository as budget_repository
import repositories.merchant_repository as merchant_repository
import repositories.transaction_repository as transaction_repository


def test_pages_load(client, sample_data):
    for url in ["/", "/spending_summary", "/spending_summary/new", "/tags", "/merchants", "/budgeting"]:
        assert client.get(url).status_code == 200, url


def test_pages_load_with_an_empty_database(client):
    for url in ["/spending_summary", "/budgeting"]:
        assert client.get(url).status_code == 200, url


def test_filtering_by_tag_only(client, sample_data):
    response = client.get(f"/spending_summary?tag_id={sample_data['groceries'].id}")
    page = response.get_data(as_text=True)

    assert response.status_code == 200
    assert "Tesco" in page
    assert "Deliveroo</td>" not in page
    assert "£112.10" in page


def test_sort_links_keep_the_current_filter(client, sample_data):
    tag_id = sample_data["groceries"].id
    page = client.get(f"/spending_summary?tag_id={tag_id}").get_data(as_text=True)

    assert f"tag_id={tag_id}&amp;sort=asc" in page


def test_creating_a_transaction(client, sample_data):
    response = client.post("/spending_summary", data={
        "amount": "9.99",
        "merchant_id": sample_data["tesco"].id,
        "tag_id": sample_data["groceries"].id,
        "transaction_date": "2023-04-20",
    })

    assert response.status_code == 302
    assert len(transaction_repository.select_all()) == 5


def test_invalid_transaction_is_rejected_with_a_message(client, sample_data):
    response = client.post("/spending_summary", data={"amount": "-5"}, follow_redirects=True)
    page = response.get_data(as_text=True)

    assert "Enter an amount" in page
    assert "Choose a merchant." in page
    assert len(transaction_repository.select_all()) == 4


def test_deleting_a_merchant_in_use_shows_a_message(client, sample_data):
    response = client.post(f"/merchants/{sample_data['tesco'].id}/delete", follow_redirects=True)

    assert "can&#39;t be deleted" in response.get_data(as_text=True)
    assert merchant_repository.select(sample_data["tesco"].id) is not None


def test_duplicate_merchant_name_shows_a_message(client, sample_data):
    response = client.post("/merchants", data={"name": "Tesco", "activated_merchant": "true"}, follow_redirects=True)

    assert "already exists" in response.get_data(as_text=True)


def test_activated_flag_is_saved_as_a_boolean(client):
    client.post("/merchants", data={"name": "Aldi", "activated_merchant": "false"})

    [aldi] = merchant_repository.select_all()
    assert aldi.activated is False


def test_setting_a_budget_from_the_budget_page(client, sample_data):
    tag_id = sample_data["groceries"].id
    response = client.post(f"/budgeting/{tag_id}", data={"monthly_limit": "100", "month": "2023-04"})

    assert response.headers["Location"].endswith("/budgeting?month=2023-04")
    page = client.get("/budgeting?month=2023-04").get_data(as_text=True)
    assert "£100.00" in page
    assert "£37.90" in page


def test_budget_page_defaults_to_the_latest_month_with_spending(client, sample_data):
    assert "April 2023" in client.get("/budgeting").get_data(as_text=True)


def test_blank_budget_removes_it(client, sample_data):
    tag_id = sample_data["groceries"].id
    budget_repository.set_limit(tag_id, 100)

    client.post(f"/budgeting/{tag_id}", data={"monthly_limit": "", "month": "2023-04"})

    summary = budget_repository.monthly_summary(date(2023, 4, 1))
    groceries = next(row for row in summary if row["tag_name"] == "Groceries")
    assert groceries["monthly_limit"] is None
