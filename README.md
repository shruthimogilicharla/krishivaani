# 🌱 KrishiVaani · कृषिवाणी

**A voice-first AI crop advisor for farmers who may not be able to read or write.**
Choose a language, answer four simple questions by voice (or by tapping pictures), and hear the three best crops for your field. Then open a **full crop plan**: the best seed variety, every growth stage with dates, when to watch for which pest and what to do, the harvest window, and results shared by other farmers in your state.

> Doomsnight ML Sprint 2026 · Tier 1 (Earth 616) · Problem 02: **AI-Based Smart Crop Recommendation System**
> Team **Challengers**: Shruthi Mogilicharla (team leader), Hithesh Maddineni

![KrishiVaani on a phone: language screen, questions in Telugu, crop results](docs/screens.png)

---

## The problem

Farmers struggle to pick the right crop as weather, soil, region and market prices change, and a wrong choice costs a whole season's income. Most crop recommenders also assume the farmer can:

1. **read** an English form, and
2. **type in lab values** (N, P, K, pH) from a soil test.

Many small farmers can do neither. KrishiVaani is built for them first.

## What KrishiVaani does

| Feature | What the farmer sees |
|---|---|
| 🗣️ **Talk mode** | Presses one big button. The app asks 4 questions aloud (state, season, soil colour, water) and understands natural answers like *"मेरा खेत पश्चिम बंगाल में है"* |
| 🌐 **4 languages** | Hindi, Telugu, Bengali, English: screen text, spoken questions, spoken results and voice understanding |
| 🖼️ **Picture-first UI** | Big picture cards for season, soil colour and water. Tapping a card says its name aloud |
| 📍 **GPS state finder** | "Find my state" fills in the state from the phone's location (works offline, no map API) |
| 📷 **Soil photo** | Take a photo of the soil and the app picks the closest soil type from its colour, on the phone itself |
| 🧾 **Soil Health Card mode** | If the farmer has lab values, enter any of them. With all 7, the ML model ranks crops directly |
| ✅ **Explainable results** | Top 3 crops with a match bar, ✓/✗ for season, area, soil and water, water need, days to harvest, and the **MSP** (government support price) |
| 🌰 **Best seed variety** | For each crop, popular public varieties (e.g. Swarna-Sub1, MTU 1010, JG 11, IPM 02-3, PU 31, JRO 204) are scored for your zone, season and water source, with the reasons shown ("survives flooding", "does well on rain alone", "resists wilt") |
| 🗓️ **Complete life cycle** | Every stage (nursery → tillering → flowering → grain filling → harvest, etc.) with real dates from your sowing date, what to do in each stage, and the current stage highlighted. Stage lengths scale with the chosen variety's duration |
| 🐛 **Pest & disease calendar** | When to watch for each major pest/disease, how to recognise it, **natural/IPM method first**, then the pesticide only if needed. Only pesticides registered in India are named; a test fails the build if any banned one appears |
| 🧺 **Harvest window** | Date range to cut/pick and the field signs of maturity (e.g. "80-85% of grains golden") |
| 👨‍🌾 **Results from farmers** | Farmers share the seed, pesticide and yield they got; the app shows state-wise totals, average yield and the best-performing variety for that crop |
| 🧤 **Safe spraying + helpline** | Label dose, protective clothing, waiting period before harvest, and a tap-to-call Kisan Call Centre button (1800-180-1551) |
| 🔊 **Read aloud + share** | Advice is spoken in the farmer's language. One tap shares it on WhatsApp so family can help |
| 📱 **Installable app (PWA)** | Add to home screen and it opens like a native app. The app shell is cached for weak networks |

## How it works

```mermaid
flowchart LR
    A[Farmer speaks or taps] --> B[Speech understanding<br/>keywords + state names in 4 languages]
    B --> C{All 7 values known?}
    C -- yes: Soil Health Card --> D[Random Forest<br/>direct prediction]
    C -- no --> E[Monte Carlo sampling<br/>400 plausible soil + season-weather samples<br/>for that state, season, soil type, water]
    E --> F[Random Forest on every sample<br/>average class probabilities]
    F --> G[Agronomy priors<br/>season fit × region fit]
    D --> H[Top 3 crops + reasons + MSP]
    G --> H
    H --> I[Cards on screen + spoken advice + WhatsApp share]
    H --> J[Crop plan: variety scoring, stage dates,<br/>pest calendar, harvest window]
    K[(Farmer results<br/>SQLite)] --> J
```

**Why the hybrid design?** A plain classifier needs exact N, P, K, temperature, humidity, pH and rainfall. A farmer without a soil test can't give those. So when values are missing, KrishiVaani:

1. builds realistic ranges from the **soil type** (e.g. black soil: high K, pH 6.8–8.2) and the **state's agro-climatic zone and season** (e.g. east humid zone, kharif: 25–32 °C, 75–95 % humidity),
2. adds water if the farmer has a canal or borewell,
3. samples 400 combinations, runs the Random Forest on all of them and averages the probabilities (uncertainty-aware, not a single guess),
4. multiplies by **season suitability** (chickpea is a rabi crop) and **regional suitability** (apple is a hill crop), then normalises.

Any value the farmer *does* know (e.g. only pH and N from a soil card) replaces its sampled range, so the answer gets sharper with every bit of real data.

## Dataset

[Crop Recommendation Dataset](https://www.kaggle.com/datasets/atharvaingle/crop-recommendation-dataset) (Atharva Ingle, Kaggle), file `data/crop_recommendation.csv`

- 2,200 rows, 22 crops × 100 rows each (perfectly balanced), no missing values or duplicates
- Features: N, P, K (soil nutrient ratio), temperature (°C), humidity (%), pH, rainfall (mm)
- Crops: rice, maize, chickpea, kidney beans, pigeon pea, moth bean, mung bean, black gram, lentil, pomegranate, banana, mango, grapes, watermelon, muskmelon, apple, orange, papaya, coconut, cotton, jute, coffee

Extra knowledge tables (`app/knowledge.py`): 30 states → 7 agro-climatic zones, season climate ranges per zone, nutrient ranges per soil type, crop season/region suitability, crop facts and names in 4 languages, and MSP from Government of India (PIB) announcements: kharif KMS 2026-27, gram and lentil RMS 2027-28, milling copra 2026.

## Model results

`python ml/train.py` compares 4 models with stratified 5-fold cross-validation on the 80 % training split, then tests the chosen one on the untouched 20 % (440 rows).

| Model | 5-fold CV accuracy |
|---|---|
| **Random Forest (chosen)** | **99.43 % ± 0.48** |
| Extra Trees | 99.15 % ± 0.36 |
| Logistic Regression | 96.82 % ± 0.66 |
| k-Nearest Neighbours | 96.31 % ± 1.19 |

| Held-out test (440 rows) | Score |
|---|---|
| Accuracy | **99.55 %** |
| Macro F1 | **99.55 %** |
| Top-3 accuracy | **100 %** |

Feature importance: rainfall 0.23, humidity 0.21, K 0.18, P 0.15, N 0.10, temperature 0.07, pH 0.05.
Full per-crop precision/recall is saved in `models/metrics.json` and served at `/api/metrics`.

## Run it

```bash
git clone https://github.com/shruthimogilicharla/krishivaani.git
cd krishivaani
python -m venv .venv && source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python ml/train.py                 # optional: the trained model is already in models/
uvicorn app.main:app --reload      # open http://127.0.0.1:8000
```

- Open it in **Google Chrome** (desktop or Android) for voice input. Speech output works in all modern browsers. If a browser has no voice input, the app says so and the picture flow still works.
- On a phone: open the site, then **Add to Home screen** to install it as an app.
- Interactive API docs: http://127.0.0.1:8000/docs
- Deploy: `render.yaml` is included (Render.com, free tier). Any host that runs `uvicorn app.main:app --host 0.0.0.0 --port $PORT` works.

## Crop plan (`app/cropcare.py`)

- **22 crops** covered: 13 field crops with stage timings as fractions of the variety's duration, and 9 fruit / plantation crops with planting-to-first-harvest timelines.
- **Variety scoring**: +region match, +season match (mismatch penalised), +rainfed/irrigated fit, +drought or flood tolerance where it matters, small bonus for disease resistance / short duration / yield. The top variety and two alternatives are returned with reasons.
- **Pest calendar**: each pest/disease is tied to growth stages, so its "watch" dates move with your sowing date. Every entry has signs → IPM first → chemical only if needed.
- **Pesticide safety**: no pesticide banned or crop-restricted in India is named (dicofol, dinocap, methomyl, chlorpyrifos, carbofuran, monocrotophos, malathion and others are checked by `tests/test_cropcare.py`). Farmers are told to use the label dose and confirm with their KVK or Kisan Call Centre.

### Farmer results (`app/reports.py`)

Farmers can record *variety, pesticide, yield (quintal/acre) and satisfaction (1-5 faces)*. Reports are stored in SQLite (`data/reports.db`, or the path in `KRISHIVAANI_DB`) and summarised per state and crop: number of reports, average yield, best variety by average yield. **The repository ships with no farmer data.** Entries created during the demo video are flagged `demo` and shown with a "demo entry" badge, so they are never mistaken for real field results.

## Tests: 280 passing

```bash
pip install -r requirements-dev.txt
playwright install chromium        # only for the browser tests (they auto-skip without it)
pytest -q
```

| File | What it checks |
|---|---|
| `tests/test_model.py` | dataset is clean and balanced, held-out accuracy ≥ 97 %, every crop's typical conditions predict that crop (22 cases), valid probabilities |
| `tests/test_recommender.py` | 13 real farmer scenarios (e.g. Maharashtra black soil kharif → cotton, Bihar rabi → lentil), every state × season (90 cases), every soil type, season logic, expert mode, partial soil card, determinism, 10 kinds of bad input rejected with clear messages |
| `tests/test_api.py` | every endpoint, 422 errors, PWA files, static assets |
| `tests/test_cropcare.py` | a plan for all 22 crops × 3 seasons (stage order, dates, harvest after sowing, pest windows), variety choice for 9 real cases, current-stage marking, **no banned pesticide anywhere**, every chemical step is conditional |
| `tests/test_reports_api.py` | plan endpoint, farmer results round trip and averages, demo flag, 9 kinds of invalid report rejected |
| `tests/test_frontend_e2e.py` | real browser: full **voice conversation in Hindi, Telugu, Bengali and English**, tap-only flow, friendly error, GPS state finder, soil-colour classifier, soil photo upload, crop plan + farmer report flow |

A headless browser has no microphone, so the end-to-end tests feed each spoken sentence through the page's simulated-microphone hook (`window.KV.hear`). Everything after that (understanding the sentence, the API call, the result cards) is the real app.

## API

`POST /api/recommend`

```json
{ "state": "west_bengal", "season": "kharif", "soil": "alluvial", "irrigated": false }
```

Optional: any of `N, P, K, temperature, humidity, ph, rainfall`, and `top_k` (1–10). With all 7 values, `state` and `season` are optional.

Response (shortened):

```json
{
  "mode": "farmer",
  "zone": "east_humid",
  "recommendations": [
    { "rank": 1, "crop": "rice", "names": {"en": "Rice (Paddy)", "hi": "धान", "te": "వరి", "bn": "ধান"},
      "match": 30.9, "model_probability": 16.7, "water": "high", "days": "110-150", "msp": 2441,
      "checks": {"season": true, "region": true, "soil": true, "water": true} }
  ]
}
```

`POST /api/plan`: `{ "crop": "rice", "state": "west_bengal", "season": "kharif", "irrigated": false, "sowing_date": "2026-06-25" }` → variety + reasons, stages with dates, pest calendar, harvest window, safety rules, farmer results.

`POST /api/reports`: `{ "state", "crop", "season", "variety", "pesticide", "yield_q_acre", "rating" }` · `GET /api/reports?state=&crop=` → summary.

Other endpoints: `GET /api/options`, `GET /api/metrics`, `GET /api/health`.

## Project structure

```
app/
  main.py          FastAPI app: API + serves the web app, service worker, manifest
  recommender.py   hybrid engine: validation, Monte Carlo sampling, priors, explanations
  knowledge.py     zones, climate, soils, crop suitability, MSP, crop names
  cropcare.py      varieties, life-cycle stages, pest & disease calendar, harvest, safety
  reports.py       farmer results store (SQLite) and state-wise summaries
ml/train.py        model comparison, evaluation, saves model + metrics + crop profiles
models/            crop_model.joblib, metrics.json, crop_profiles.json
data/              crop_recommendation.csv
static/            index.html, app.js (UI + voice), i18n.js (4 languages), styles.css, sw.js, manifest, fonts, icons
tests/             280 tests (model, engine, crop plan, API, browser end-to-end)
```

## Limitations (honest notes)

- The training data is a public benchmark dataset, not field trials. Climate and soil ranges are approximate season normals per zone, so results are guidance, not a guarantee. Farmers should confirm with their local Krishi Vigyan Kendra.
- Voice understanding uses keyword and name matching on the browser's speech-to-text. Unusual dialect words may need a picture tap instead.
- Variety lists are examples of popular public varieties; seed availability differs by district. Pest advice is general IPM guidance, not a substitute for a field visit.
- Farmer results start empty; their value grows as real farmers contribute.
- Speech voices depend on the phone. Most Android phones with Google's speech service have Hindi, Telugu and Bengali voices.

## Future scope

- Live weather from IMD / Open-Meteo, and district-level climate
- Mandi (APMC) price trends from Agmarknet for profit-aware ranking
- More languages (Marathi, Tamil, Kannada, Odia) and a missed-call / IVR version for feature phones
- Soil Health Card scan with OCR, and fertiliser dose advice
- Offline on-device model (ONNX) for areas with no network

## Credits

- Dataset: Crop Recommendation Dataset by Atharva Ingle (Kaggle)
- MSP: Press Information Bureau, Government of India
- Banned / restricted pesticide list: Ministry of Agriculture & Farmers Welfare orders (incl. S.O. 4294(E), 2023)
- Fonts: Noto Sans Devanagari / Telugu / Bengali and Baloo 2 (SIL Open Font License)
- Built with FastAPI, scikit-learn, Web Speech API

License: MIT
