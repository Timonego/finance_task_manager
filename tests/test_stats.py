def _setup(client):
    plan = client.post(
        "/plans",
        json={"title": "P", "month": 6, "year": 2026, "planned_budget": 20000},
    ).json()
    t1 = client.post(
        f"/plans/{plan['id']}/tasks",
        json={"title": "Food", "category": "food", "planned_amount": 10000},
    ).json()
    t2 = client.post(
        f"/plans/{plan['id']}/tasks",
        json={"title": "Fun", "category": "entertainment", "planned_amount": 5000},
    ).json()
    client.post(f"/tasks/{t1['id']}/expenses", json={"amount": 8500})
    client.post(f"/tasks/{t2['id']}/expenses", json={"amount": 6000})
    return plan


def test_month_stats(client):
    plan = _setup(client)
    resp = client.get(f"/stats/month/{plan['id']}")
    assert resp.status_code == 200
    body = resp.json()
    assert body["total_planned"] == 15000
    assert body["total_actual"] == 14500
    assert body["remaining_budget"] == 5500
    assert body["overspent_amount"] == 0
    assert body["completion_percentage"] == 72.5


def test_category_stats(client):
    plan = _setup(client)
    resp = client.get(f"/stats/categories/{plan['id']}")
    assert resp.status_code == 200
    cats = resp.json()["categories"]
    assert cats["food"] == {"planned": 10000, "actual": 8500}
    assert cats["entertainment"] == {"planned": 5000, "actual": 6000}


def test_stats_plan_not_found(client):
    assert client.get("/stats/month/9999").status_code == 404
    assert client.get("/stats/categories/9999").status_code == 404
