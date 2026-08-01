# Imports and path setup
import sys
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.main import app, store
from src.storage import ExpenseStore

# The fixture - Sets up a temporary store for testing, ensuring that each test runs in isolation without affecting the main data store
@pytest.fixture
def client(tmp_path, monkeypatch):
    """Point the app's store at a throwaway JSON file for each test"""
    test_store = ExpenseStore(data_file=tmp_path / "expenses.json")
    monkeypatch.setattr("src.main.store", test_store)
    yield TestClient(app)

SAMPLE = {
    "title": "Groceries",
    "amount": 45.50,
    "category": "Food",
    "date": "2026-07-01",
}

# Checks the root route responds at all (basic sanity check the app is wired up)
def test_root_ok(client):
    resp = client.get("/")
    assert resp.status_code == 200

# Checks that a valid expense is created with a 201 status & the right fields, including a server-assigned id
def test_add_expense(client):
    resp = client.post("/expenses", json=SAMPLE)
    assert resp.status_code == 201
    body = resp.json()
    assert body["id"] == 1
    assert body["title"] == "Groceries"
    assert body["amount"] == 45.50
    assert body["category"] == "Food"
    assert body["date"] == "2026-07-01"

# Checks that amount=0 & negative amounts are both rejected 
def test_add_expense_rejects_non_positive_amount(client):
    bad = {**SAMPLE, "amount": 0}
    resp = client.post("/expenses", json=bad)
    assert resp.status_code == 422

    bad_negative = {**SAMPLE, "amount": -10}
    resp = client.post("/expenses", json=bad_negative)
    assert resp.status_code == 422

# Checks that a title of only whitespace is rejected 
def test_add_expense_rejects_blank_title(client):
    bad = {**SAMPLE, "title": "   "}
    resp = client.post("/expenses", json=bad)
    assert resp.status_code == 422

# Checks that an unrecognized category is rejected on write, since category is a Category enum
def test_add_expense_rejects_invalid_category(client):
    bad = {**SAMPLE, "category": "Banana"}
    resp = client.post("/expenses", json=bad)
    assert resp.status_code == 422

# Checks that listing with no expenses yet returns an empty list, not an error
def test_list_expenses_empty(client):
    resp = client.get("/expenses")
    assert resp.status_code == 200
    assert resp.json() == []

# Checks that listing returns every expense that was added
def test_list_expenses_returns_all(client):
    client.post("/expenses", json=SAMPLE)
    client.post("/expenses", json={**SAMPLE, "title": "Bus ticket", "amount": 2, "category": "Transport"})

    resp = client.get("/expenses")
    assert resp.status_code == 200
    assert len(resp.json()) == 2

# Checks that category=Food returns only the expenses that match that exact category
def test_filter_by_category(client):
    client.post("/expenses", json=SAMPLE)
    client.post("/expenses", json={**SAMPLE, "title": "Bus ticket", "amount": 2, "category": "Transport"})
    # category must be exact casing here 
    client.post("/expenses", json={**SAMPLE, "title": "Coffee", "amount": 3, "category": "Food"})

    resp = client.get("/expenses", params={"category": "Food"})
    assert resp.status_code == 200
    titles = {e["title"] for e in resp.json()}
    assert titles == {"Groceries", "Coffee"}

# Checks that the filter itself is case-insensitive (category=food and category=FOOD both match "Food")
def test_filter_by_category_is_case_insensitive(client):
    client.post("/expenses", json=SAMPLE)  # stored with category "Food"

    resp_lower = client.get("/expenses", params={"category": "food"})
    resp_upper = client.get("/expenses", params={"category": "FOOD"})

    assert resp_lower.status_code == 200
    assert resp_upper.status_code == 200
    assert len(resp_lower.json()) == 1
    assert len(resp_upper.json()) == 1

# Checks that filtering by a real, valid category with no matching expenses returns an empty list, not an error
def test_filter_by_category_no_matches(client):
    client.post("/expenses", json=SAMPLE)
    resp = client.get("/expenses", params={"category": "Entertainment"})
    assert resp.status_code == 200
    assert resp.json() == []

# Checks that filtering by a category that isn't in the enum at all is rejected with a 422
def test_filter_rejects_invalid_category(client):
    resp = client.get("/expenses", params={"category": "Banana"})
    assert resp.status_code == 422

# Checks that fetching one expense by its id returns the right expense
def test_get_single_expense(client):
    created = client.post("/expenses", json=SAMPLE).json()
    resp = client.get(f"/expenses/{created['id']}")
    assert resp.status_code == 200
    assert resp.json()["title"] == "Groceries"

# Checks that fetching an id that was never created returns a 404, not a crash
def test_get_single_expense_not_found(client):
    resp = client.get("/expenses/999")
    assert resp.status_code == 404

# Checks that /expenses/total correctly sums the overall total & groups totals by category
def test_totals_overall_and_by_category(client):
    client.post("/expenses", json={**SAMPLE, "amount": 40, "category": "Food"})
    client.post("/expenses", json={**SAMPLE, "amount": 10, "category": "Food"})
    client.post("/expenses", json={**SAMPLE, "amount": 25, "category": "Transport"})

    resp = client.get("/expenses/total")
    assert resp.status_code == 200
    body = resp.json()
    assert body["overall_total"] == 75
    by_cat = {row["category"]: row["total"] for row in body["by_category"]}
    assert by_cat == {"Food": 50, "Transport": 25}

# Checks that totals on an empty store return zero & an empty breakdown, not an error
def test_totals_empty(client):
    resp = client.get("/expenses/total")
    assert resp.status_code == 200
    assert resp.json() == {"overall_total": 0, "by_category": []}

# Checks that deleting an existing expense returns 204 & the expense is actually gone afterward
def test_delete_expense(client):
    created = client.post("/expenses", json=SAMPLE).json()
    resp = client.delete(f"/expenses/{created['id']}")
    assert resp.status_code == 204

    resp = client.get(f"/expenses/{created['id']}")
    assert resp.status_code == 404

# Checks that deleting an id that doesn't exist returns 404, not a crash or a false success
def test_delete_nonexistent_expense(client):
    resp = client.delete("/expenses/12345")
    assert resp.status_code == 404

# Checks that ids keep climbing upward & are never reused, even after a delete
def test_ids_increment_and_are_stable_after_delete(client):
    a = client.post("/expenses", json=SAMPLE).json()
    b = client.post("/expenses", json=SAMPLE).json()
    assert b["id"] == a["id"] + 1

    client.delete(f"/expenses/{a['id']}")
    c = client.post("/expenses", json=SAMPLE).json()
    assert c["id"] == b["id"] + 1