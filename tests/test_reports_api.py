"""Plan and farmer-results API tests (uses a temporary database)."""
import os
import tempfile

import pytest
from fastapi.testclient import TestClient


@pytest.fixture()
def client(monkeypatch):
    d = tempfile.mkdtemp()
    monkeypatch.setenv("KRISHIVAANI_DB", os.path.join(d, "t.db"))
    from app.main import app
    return TestClient(app)


def test_plan_endpoint(client):
    r = client.post("/api/plan", json={"crop": "cotton", "state": "telangana", "season": "kharif",
                                       "irrigated": False, "sowing_date": "2026-06-15"})
    assert r.status_code == 200
    p = r.json()
    assert p["names"]["te"] == "పత్తి"
    assert p["stages"][0]["start"] == "2026-06-15"
    assert any("Pink bollworm" in x["name"] for x in p["pests"])
    assert p["farmer_results"]["count"] == 0


def test_plan_rejects_bad_input(client):
    assert client.post("/api/plan", json={"crop": "unicorn"}).status_code == 422
    assert client.post("/api/plan", json={"crop": "rice", "state": "mars"}).status_code == 422
    assert client.post("/api/plan", json={"crop": "rice", "season": "spring"}).status_code == 422
    assert client.post("/api/plan", json={"crop": "rice", "sowing_date": "not-a-date"}).status_code == 422


def test_plan_without_date_uses_today(client):
    r = client.post("/api/plan", json={"crop": "maize"})
    assert r.status_code == 200 and r.json()["sowing_date"]


def test_reports_round_trip_and_summary(client):
    base = {"state": "west_bengal", "crop": "rice", "season": "kharif", "rating": 4}
    client.post("/api/reports", json={**base, "variety": "Swarna-Sub1", "pesticide": "Tricyclazole", "yield_q_acre": 22})
    client.post("/api/reports", json={**base, "variety": "Swarna-Sub1", "yield_q_acre": 20, "rating": 5})
    r = client.post("/api/reports", json={**base, "variety": "IR 64", "yield_q_acre": 18, "demo": True})
    s = r.json()["summary"]
    assert s["count"] == 3 and s["demo_count"] == 1
    assert s["avg_yield"] == 20.0
    assert s["by_variety"][0]["variety"] == "Swarna-Sub1" and s["by_variety"][0]["avg_yield"] == 21.0
    assert client.get("/api/reports", params={"state": "west_bengal", "crop": "rice"}).json()["count"] == 3
    assert client.get("/api/reports", params={"state": "bihar", "crop": "rice"}).json()["count"] == 0
    plan = client.post("/api/plan", json={"crop": "rice", "state": "west_bengal", "season": "kharif"}).json()
    assert plan["farmer_results"]["count"] == 3


@pytest.mark.parametrize("bad", [
    {"yield_q_acre": -1}, {"yield_q_acre": 500}, {"rating": 0}, {"rating": 9}, {"variety": ""},
    {"variety": "x" * 61}, {"state": "atlantis"}, {"crop": "unicorn"}, {"season": "monsoon"},
])
def test_reports_validation(client, bad):
    body = {"state": "bihar", "crop": "lentil", "variety": "HUL 57", "yield_q_acre": 6, "rating": 3, **bad}
    assert client.post("/api/reports", json=body).status_code == 422


def test_html_in_report_is_stored_as_text(client):
    r = client.post("/api/reports", json={"state": "bihar", "crop": "lentil", "variety": "<b>x</b>",
                                          "yield_q_acre": 5, "rating": 3})
    assert r.json()["summary"]["recent"][0]["variety"] == "<b>x</b>"  # rendered with textContent in the app
