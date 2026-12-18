"""End-to-end browser test: pick a language, answer 4 questions by voice, hear the result.

A headless browser has no microphone, so the test feeds each spoken sentence through
the page's simulated-microphone hook (window.KV.hear). Everything else - language gate,
speech understanding, API call, result cards - is the real app.
Skipped automatically when Playwright or Chrome is not installed.
"""
import shutil
import socket
import threading
import time

import pytest

playwright = pytest.importorskip("playwright.sync_api")
CHROME = shutil.which("google-chrome") or shutil.which("chromium") or shutil.which("chromium-browser")


def _free_port():
    s = socket.socket(); s.bind(("127.0.0.1", 0)); p = s.getsockname()[1]; s.close(); return p


@pytest.fixture(scope="module")
def base_url(tmp_path_factory):
    import os
    os.environ["KRISHIVAANI_DB"] = str(tmp_path_factory.mktemp("db") / "e2e.db")
    import uvicorn
    from app.main import app
    port = _free_port()
    server = uvicorn.Server(uvicorn.Config(app, host="127.0.0.1", port=port, log_level="warning"))
    th = threading.Thread(target=server.run, daemon=True); th.start()
    for _ in range(100):
        if server.started: break
        time.sleep(0.05)
    yield f"http://127.0.0.1:{port}"
    server.should_exit = True


@pytest.fixture(scope="module")
def browser():
    with playwright.sync_playwright() as p:
        try:
            b = p.chromium.launch(executable_path=CHROME, args=["--no-sandbox"]) if CHROME else p.chromium.launch()
        except Exception as e:  # pragma: no cover
            pytest.skip(f"no browser available: {e}")
        yield b
        b.close()


VOICE_CASES = [
    ("hi", ["मेरा खेत पश्चिम बंगाल में है", "खरीफ में", "नदी वाली मिट्टी", "हाँ नहर है"], "rice", "धान"),
    ("te", ["మహారాష్ట్ర", "వర్షాకాలం", "నల్ల రేగడి", "లేదు"], "cotton", "పత్తి"),
    ("bn", ["বিহার", "শীত", "পলি মাটি", "না"], "lentil", "মসুর"),
    ("en", ["Rajasthan", "monsoon", "sandy", "no only rain"], "mothbeans", "Moth bean"),
]


def _wait_listening(page):
    page.wait_for_function("window.KV && KV.isListening()", timeout=20000)


@pytest.mark.parametrize("lang,answers,crop,label", VOICE_CASES)
def test_voice_conversation_end_to_end(base_url, browser, lang, answers, crop, label):
    page = browser.new_page()
    errors = []
    page.on("pageerror", lambda e: errors.append(str(e)))
    page.goto(base_url)
    page.click(f"#gateLangs button[data-lang='{lang}']")
    assert page.is_hidden("#langGate")
    page.evaluate("KV.useSimulatedMic(true)")
    page.click("#talkBtn")
    for said in answers:
        _wait_listening(page)
        assert page.evaluate("(t) => KV.hear(t)", said)
    page.wait_for_selector(".rc", timeout=25000)
    first = page.locator(".rc").first
    assert first.get_attribute("data-crop") == crop
    assert label in first.inner_text()
    assert errors == []
    page.close()


def test_tap_only_flow(base_url, browser):
    page = browser.new_page()
    page.goto(base_url)
    page.click("#gateLangs button[data-lang='en']")
    page.select_option("#state", "kerala")
    page.click(".opt[data-group='season'][data-id='kharif']")
    page.click(".opt[data-group='soil'][data-id='laterite']")
    page.click(".opt[data-group='water'][data-id='rain']")
    page.click("#goBtn")
    page.wait_for_selector(".rc")
    crops = [c.get_attribute("data-crop") for c in page.locator(".rc").all()]
    assert "coconut" in crops and len(crops) == 3
    page.close()


def test_missing_state_shows_friendly_error(base_url, browser):
    page = browser.new_page()
    page.goto(base_url)
    page.click("#gateLangs button[data-lang='hi']")
    page.click("#goBtn")
    assert "पहले राज्य" in page.inner_text("#formError")
    page.close()


def test_gps_finds_state(base_url, browser):
    ctx = browser.new_context(geolocation={"latitude": 22.57, "longitude": 88.36}, permissions=["geolocation"])
    page = ctx.new_page()
    page.goto(base_url)
    page.click("#gateLangs button[data-lang='en']")
    page.click("#gpsBtn")
    page.wait_for_function("document.getElementById('state').value === 'west_bengal'", timeout=10000)
    ctx.close()


@pytest.mark.parametrize("lat,lon,state", [(17.39, 78.49, "telangana"), (19.08, 72.88, "maharashtra"),
                                           (26.85, 80.95, "uttar_pradesh"), (13.08, 80.27, "tamil_nadu")])
def test_nearest_state_lookup(base_url, browser, lat, lon, state):
    page = browser.new_page()
    page.goto(base_url)
    assert page.evaluate(f"KV.nearestState({lat}, {lon})") == state
    assert page.evaluate("KV.nearestState(51.5, -0.12)") is None
    page.close()


@pytest.mark.parametrize("rgb,soil", [([40, 34, 30], "black"), ([170, 70, 45], "red"),
                                      ([225, 198, 142], "sandy"), ([168, 137, 98], "alluvial")])
def test_soil_colour_classifier(base_url, browser, rgb, soil):
    page = browser.new_page()
    page.goto(base_url)
    assert page.evaluate(f"KV.soilFromRGB({rgb})") == soil
    page.close()


def test_soil_photo_upload_selects_soil(base_url, browser, tmp_path):
    from PIL import Image
    import random
    img = Image.new("RGB", (300, 300))
    px = img.load()
    rnd = random.Random(1)
    for x in range(300):
        for y in range(300):
            v = rnd.randint(-12, 12)
            px[x, y] = (46 + v, 38 + v, 34 + v)
    path = tmp_path / "black_soil.jpg"; img.save(path)
    page = browser.new_page()
    page.goto(base_url)
    page.click("#gateLangs button[data-lang='en']")
    page.set_input_files("#soilPhoto", str(path))
    page.wait_for_selector(".opt[data-group='soil'][data-id='black'][aria-pressed='true']", timeout=10000)
    assert "Black soil" in page.inner_text("#photoText")
    page.close()


def test_crop_plan_and_farmer_report_flow(base_url, browser, tmp_path, monkeypatch):
    page = browser.new_page()
    page.goto(base_url)
    page.click("#gateLangs button[data-lang='hi']")
    page.select_option("#state", "west_bengal")
    page.click(".opt[data-group='season'][data-id='kharif']")
    page.click(".opt[data-group='soil'][data-id='alluvial']")
    page.click(".opt[data-group='water'][data-id='rain']")
    page.click("#goBtn")
    page.wait_for_selector(".rc .plan-btn")
    page.click(".rc .plan-btn >> nth=0")
    page.wait_for_selector("#timeline li")
    assert "धान" in page.inner_text("#planTitle")
    assert "Swarna" in page.inner_text("#varietyCard")
    assert page.locator("#pestCards .pest").count() >= 3
    assert "1800-180-1551" in page.inner_text("#kccLink")
    page.fill("#sowDate", "2026-06-25"); page.dispatch_event("#sowDate", "change")
    page.wait_for_function("document.querySelector('#timeline li .tl-date').textContent.includes('2026')")
    page.evaluate("KV.demoReports(true)")
    page.click("#reportBox summary")
    page.fill("input[name='variety']", "Swarna-Sub1")
    page.fill("input[name='yield_q_acre']", "21")
    page.click("#ratingBox button[data-rating='5']")
    page.click("#reportForm button[type='submit']")
    page.wait_for_selector("#farmerResults .fr-row")
    assert "Swarna-Sub1" in page.inner_text("#farmerResults")
    page.close()
