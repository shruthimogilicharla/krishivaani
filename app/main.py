"""KrishiVaani API + web app.

Run:  uvicorn app.main:app --reload   (then open http://127.0.0.1:8000)
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Optional

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from datetime import date

from . import cropcare
from . import knowledge as K
from . import reports
from .recommender import FEATURES, FarmInput, InputError, recommend

ROOT = Path(__file__).resolve().parents[1]
STATIC = ROOT / "static"

app = FastAPI(title="KrishiVaani", version="1.0.0",
              description="Voice-first AI crop recommendation for every farmer.")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])


class RecommendRequest(BaseModel):
    state: Optional[str] = Field(None, examples=["west_bengal"])
    season: Optional[str] = Field(None, examples=["kharif"])
    soil: Optional[str] = Field("unknown", examples=["alluvial"])
    irrigated: bool = False
    N: Optional[float] = None
    P: Optional[float] = None
    K: Optional[float] = None
    temperature: Optional[float] = None
    humidity: Optional[float] = None
    ph: Optional[float] = None
    rainfall: Optional[float] = None
    top_k: int = Field(3, ge=1, le=10)


@app.get("/api/health")
def health():
    return {"status": "ok"}


@app.get("/api/options")
def options():
    return {"states": sorted(K.STATE_ZONE), "seasons": list(K.SEASONS), "soils": list(K.SOILS),
            "crops": {c: v["names"] for c, v in K.CROPS.items()}}


@app.get("/api/metrics")
def metrics():
    path = ROOT / "models" / "metrics.json"
    data = json.loads(path.read_text())
    data.pop("per_crop", None)
    return data


@app.post("/api/recommend")
def api_recommend(req: RecommendRequest):
    values = {f: getattr(req, f) for f in FEATURES if getattr(req, f) is not None}
    try:
        return recommend(FarmInput(state=req.state, season=req.season, soil=req.soil,
                                   irrigated=req.irrigated, values=values), top_k=req.top_k)
    except InputError as e:
        raise HTTPException(status_code=422, detail=str(e)) from None


class PlanRequest(BaseModel):
    crop: str
    state: Optional[str] = None
    season: Optional[str] = None
    irrigated: bool = False
    sowing_date: Optional[date] = None


@app.post("/api/plan")
def api_plan(req: PlanRequest):
    crop = req.crop.strip().lower()
    if crop not in cropcare.C:
        raise HTTPException(422, f"Unknown crop '{req.crop}'.")
    state = (req.state or "").strip().lower().replace(" ", "_") or None
    if state and state not in K.STATE_ZONE:
        raise HTTPException(422, f"Unknown state '{req.state}'.")
    season = (req.season or "").strip().lower() or None
    if season and season not in K.SEASONS:
        raise HTTPException(422, f"Season must be one of {K.SEASONS}.")
    sow = req.sowing_date or date.today()
    plan = cropcare.build_plan(crop, K.STATE_ZONE.get(state) if state else None, season, req.irrigated, sow)
    plan["names"] = K.CROPS[crop]["names"]
    plan["emoji"] = K.CROPS[crop]["emoji"]
    if state:
        plan["farmer_results"] = reports.summary(state, crop)
    return plan


class ReportRequest(BaseModel):
    state: str
    crop: str
    season: Optional[str] = None
    variety: str = Field(..., min_length=1, max_length=60)
    pesticide: Optional[str] = Field(None, max_length=60)
    yield_q_acre: float = Field(..., ge=0, le=80)
    rating: int = Field(..., ge=1, le=5)
    demo: bool = False


@app.post("/api/reports")
def api_add_report(req: ReportRequest):
    state = req.state.strip().lower().replace(" ", "_")
    crop = req.crop.strip().lower()
    if state not in K.STATE_ZONE:
        raise HTTPException(422, f"Unknown state '{req.state}'.")
    if crop not in K.CROPS:
        raise HTTPException(422, f"Unknown crop '{req.crop}'.")
    if req.season and req.season not in K.SEASONS:
        raise HTTPException(422, "Bad season.")
    rid = reports.add(state, crop, req.season, req.variety, req.pesticide, req.yield_q_acre, req.rating, req.demo)
    return {"id": rid, "summary": reports.summary(state, crop)}


@app.get("/api/reports")
def api_reports(state: str, crop: str):
    return reports.summary(state.strip().lower(), crop.strip().lower())


@app.get("/")
def index():
    return FileResponse(STATIC / "index.html")


@app.get("/sw.js")
def service_worker():
    return FileResponse(STATIC / "sw.js", media_type="application/javascript",
                        headers={"Service-Worker-Allowed": "/", "Cache-Control": "no-cache"})


@app.get("/manifest.webmanifest")
def manifest():
    return FileResponse(STATIC / "manifest.webmanifest", media_type="application/manifest+json")


app.mount("/static", StaticFiles(directory=STATIC), name="static")
