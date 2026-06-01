def test_create_plan(client):
    resp = client.post(
        "/plans",
        json={"title": "June", "month": 6, "year": 2026, "planned_budget": 1000},
    )
    assert resp.status_code == 201
    body = resp.json()
    assert body["id"] > 0
    assert body["title"] == "June"


def test_create_plan_invalid_month(client):
    resp = client.post(
        "/plans",
        json={"title": "Bad", "month": 13, "year": 2026, "planned_budget": 1000},
    )
    assert resp.status_code == 422


def test_create_plan_invalid_year(client):
    resp = client.post(
        "/plans",
        json={"title": "Bad", "month": 6, "year": 2020, "planned_budget": 1000},
    )
    assert resp.status_code == 422


def test_create_plan_invalid_budget(client):
    resp = client.post(
        "/plans",
        json={"title": "Bad", "month": 6, "year": 2026, "planned_budget": 0},
    )
    assert resp.status_code == 422


def test_get_plan_not_found(client):
    assert client.get("/plans/9999").status_code == 404


def test_list_plans_pagination(client, sample_plan):
    resp = client.get("/plans?limit=10&offset=0")
    assert resp.status_code == 200
    body = resp.json()
    assert body["total"] == 1
    assert body["limit"] == 10
    assert len(body["items"]) == 1


def test_update_and_delete_plan(client, sample_plan):
    pid = sample_plan["id"]
    upd = client.put(f"/plans/{pid}", json={"title": "Updated"})
    assert upd.status_code == 200
    assert upd.json()["title"] == "Updated"

    assert client.delete(f"/plans/{pid}").status_code == 204
    assert client.get(f"/plans/{pid}").status_code == 404
