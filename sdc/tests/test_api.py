def test_health(client):
    assert client.get("/api/health").json()["status"] == "ok"


def test_list_breaks(client):
    breaks = client.get("/api/breaks").json()
    assert len(breaks) == 6 and breaks[0]["break_id"] == "BRK-0001"


def test_run_then_approve(client):
    run = client.post("/api/breaks/BRK-0001/runs").json()
    assert run["status"] == "awaiting_approval"
    assert run["draft_message"]
    done = client.post(
        f"/api/runs/{run['thread_id']}/decision", json={"decision": "approve", "reviewer": "analyst-2"}
    ).json()
    assert done["status"] == "done"


def test_decision_on_finished_run_is_rejected(client):
    run = client.post("/api/breaks/BRK-0006/runs").json()
    assert run["status"] == "escalated"
    resp = client.post(
        f"/api/runs/{run['thread_id']}/decision", json={"decision": "approve", "reviewer": "x"}
    )
    assert resp.status_code == 409


def test_unknown_break_returns_404(client):
    assert client.post("/api/breaks/NOPE/runs").status_code == 404


def test_invalid_decision_returns_422(client):
    run = client.post("/api/breaks/BRK-0001/runs").json()
    resp = client.post(f"/api/runs/{run['thread_id']}/decision", json={"decision": "yolo", "reviewer": "x"})
    assert resp.status_code == 422
