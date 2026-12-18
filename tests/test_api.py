"""HTTP API tests using FastAPI's TestClient."""
from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_health():
    assert client.get("/api/health").json() == {"status": "ok"}


def test_options_lists_states_seasons_soils():
    data = client.get("/api/options").json()
    assert "west_bengal" in data["states"] and len(data["states"]) == 30
    assert data["seasons"] == ["kharif", "rabi", "zaid"]
    assert "unknown" in data["soils"]
    assert data["crops"]["rice"]["hi"] == "धान"


def test_metrics_endpoint():
    data = client.get("/api/metrics").json()
    assert data["chosen_model"] == "random_forest"
    assert data["test_accuracy"] >= 0.97


def test_recommend_farmer_mode():
    r = client.post("/api/recommend", json={"state": "west_bengal", "season": "kharif", "soil": "alluvial"})
    assert r.status_code == 200
    body = r.json()
    assert body["mode"] == "farmer"
    assert body["recommendations"][0]["crop"] == "rice"


def test_recommend_expert_mode():
    r = client.post("/api/recommend", json={"N": 118, "P": 46, "K": 20, "temperature": 24,
                                            "humidity": 80, "ph": 6.9, "rainfall": 80})
    assert r.status_code == 200
    assert r.json()["recommendations"][0]["crop"] == "cotton"


def test_recommend_rejects_unknown_state():
    r = client.post("/api/recommend", json={"state": "narnia", "season": "kharif"})
    assert r.status_code == 422
    assert "Unknown state" in r.json()["detail"]


def test_recommend_rejects_missing_info():
    r = client.post("/api/recommend", json={})
    assert r.status_code == 422


def test_recommend_rejects_out_of_range():
    r = client.post("/api/recommend", json={"state": "bihar", "season": "rabi", "ph": 42})
    assert r.status_code == 422


def test_recommend_rejects_wrong_types():
    r = client.post("/api/recommend", json={"state": "bihar", "season": "rabi", "N": "lots"})
    assert r.status_code == 422


def test_top_k_bounds():
    assert client.post("/api/recommend", json={"state": "bihar", "season": "rabi", "top_k": 0}).status_code == 422
    r = client.post("/api/recommend", json={"state": "bihar", "season": "rabi", "top_k": 5})
    assert len(r.json()["recommendations"]) == 5


def test_web_app_and_assets_are_served():
    home = client.get("/")
    assert home.status_code == 200 and "KrishiVaani" in home.text
    for path in ["/static/app.js", "/static/i18n.js", "/static/styles.css",
                 "/static/fonts/noto-sans-telugu-telugu-400-normal.woff2"]:
        assert client.get(path).status_code == 200, path


def test_pwa_files_are_served():
    sw = client.get("/sw.js")
    assert sw.status_code == 200 and sw.headers["service-worker-allowed"] == "/"
    m = client.get("/manifest.webmanifest")
    assert m.status_code == 200 and m.json()["display"] == "standalone"
    assert client.get("/static/icons/icon-512.png").status_code == 200
