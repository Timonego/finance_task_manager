def _make_task(client, plan_id, planned=10000, category="food"):
    return client.post(
        f"/plans/{plan_id}/tasks",
        json={"title": "T", "category": category, "planned_amount": planned},
    )


def test_create_task(client, sample_plan):
    resp = _make_task(client, sample_plan["id"])
    assert resp.status_code == 201
    body = resp.json()
    assert body["status"] == "planned"
    assert body["actual_amount"] == 0


def test_create_task_invalid_amount(client, sample_plan):
    resp = _make_task(client, sample_plan["id"], planned=0)
    assert resp.status_code == 422


def test_task_on_missing_plan(client):
    resp = _make_task(client, 9999)
    assert resp.status_code == 404


def test_expense_updates_status_in_progress(client, sample_plan):
    task = _make_task(client, sample_plan["id"], planned=10000).json()
    resp = client.post(f"/tasks/{task['id']}/expenses", json={"amount": 4000})
    assert resp.status_code == 201

    updated = client.get(f"/plans/{sample_plan['id']}/tasks").json()["items"][0]
    assert updated["actual_amount"] == 4000
    assert updated["status"] == "in_progress"


def test_expense_completed_and_exceeded(client, sample_plan):
    task = _make_task(client, sample_plan["id"], planned=1000).json()
    client.post(f"/tasks/{task['id']}/expenses", json={"amount": 1000})
    t = client.get(f"/plans/{sample_plan['id']}/tasks").json()["items"][0]
    assert t["status"] == "completed"

    client.post(f"/tasks/{task['id']}/expenses", json={"amount": 50})
    t = client.get(f"/plans/{sample_plan['id']}/tasks").json()["items"][0]
    assert t["status"] == "exceeded"
    assert t["actual_amount"] == 1050


def test_expense_invalid_amount(client, sample_plan):
    task = _make_task(client, sample_plan["id"]).json()
    resp = client.post(f"/tasks/{task['id']}/expenses", json={"amount": -5})
    assert resp.status_code == 422


def test_filter_tasks_by_category(client, sample_plan):
    _make_task(client, sample_plan["id"], category="food")
    _make_task(client, sample_plan["id"], category="transport")
    resp = client.get(f"/plans/{sample_plan['id']}/tasks?category=food")
    assert resp.status_code == 200
    items = resp.json()["items"]
    assert len(items) == 1
    assert items[0]["category"] == "food"


def test_patch_and_delete_task(client, sample_plan):
    task = _make_task(client, sample_plan["id"]).json()
    patched = client.patch(f"/tasks/{task['id']}", json={"title": "New"})
    assert patched.status_code == 200
    assert patched.json()["title"] == "New"
    assert client.delete(f"/tasks/{task['id']}").status_code == 204
