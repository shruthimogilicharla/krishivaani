"""Hybrid crop recommender: Random Forest + agronomy knowledge.

Two ways in:
* Expert mode - all 7 values known (e.g. from a Soil Health Card plus weather):
  the Random Forest ranks crops directly.
* Farmer mode - only state, season, soil colour and water source known:
  unknown values are sampled many times from realistic ranges for that soil and
  that state's season (Monte Carlo), the model scores every sample, and the
  averaged probabilities are combined with season and region suitability.
  This lets a farmer with no lab report still get a grounded answer.
"""
from __future__ import annotations

import json
from dataclasses import dataclass, field
from functools import lru_cache
from pathlib import Path
from typing import Optional

import joblib
import numpy as np

from . import knowledge as K

ROOT = Path(__file__).resolve().parents[1]
MODEL_PATH = ROOT / "models" / "crop_model.joblib"
PROFILE_PATH = ROOT / "models" / "crop_profiles.json"
FEATURES = ["N", "P", "K", "temperature", "humidity", "ph", "rainfall"]
LIMITS = {  # hard validity limits for any input value
    "N": (0, 200), "P": (0, 200), "K": (0, 250), "temperature": (-5, 50),
    "humidity": (0, 100), "ph": (3.0, 10.0), "rainfall": (0, 500),
}
N_SAMPLES = 400
ML_WEIGHT = 0.7  # exponent on model probability; season/region priors carry the rest


@dataclass
class FarmInput:
    state: Optional[str] = None
    season: Optional[str] = None
    soil: Optional[str] = "unknown"
    irrigated: bool = False
    values: dict = field(default_factory=dict)  # any of FEATURES the farmer knows


class InputError(ValueError):
    pass


@lru_cache(maxsize=1)
def _bundle():
    if not MODEL_PATH.exists():
        raise FileNotFoundError("Model not found. Run: python ml/train.py")
    return joblib.load(MODEL_PATH)


@lru_cache(maxsize=1)
def _profiles():
    return json.loads(PROFILE_PATH.read_text())


def validate(inp: FarmInput) -> FarmInput:
    if inp.state is not None:
        inp.state = inp.state.strip().lower().replace(" ", "_").replace("&", "")
        if inp.state not in K.STATE_ZONE:
            raise InputError(f"Unknown state '{inp.state}'.")
    if inp.season is not None:
        inp.season = inp.season.strip().lower()
        if inp.season not in K.SEASONS:
            raise InputError(f"Season must be one of {K.SEASONS}.")
    inp.soil = (inp.soil or "unknown").strip().lower()
    if inp.soil not in K.SOILS:
        raise InputError(f"Soil must be one of {K.SOILS}.")
    clean = {}
    for key, val in (inp.values or {}).items():
        if val is None or val == "":
            continue
        if key not in FEATURES:
            raise InputError(f"Unknown field '{key}'.")
        try:
            v = float(val)
        except (TypeError, ValueError):
            raise InputError(f"'{key}' must be a number.") from None
        if not np.isfinite(v):
            raise InputError(f"'{key}' must be a finite number.")
        lo, hi = LIMITS[key]
        if not lo <= v <= hi:
            raise InputError(f"'{key}' must be between {lo} and {hi}.")
        clean[key] = v
    inp.values = clean
    expert = len(clean) == len(FEATURES)
    if not expert and (inp.state is None or inp.season is None):
        missing = [f for f in FEATURES if f not in clean]
        raise InputError(
            "Give state and season, or all 7 soil and weather values. "
            f"Missing: {', '.join(missing)}."
        )
    return inp


def _ranges(inp: FarmInput) -> dict:
    """Plausible (low, high) range for every feature we do not know."""
    rng = dict(K.SOIL[inp.soil])
    if inp.state and inp.season:
        clim = dict(K.CLIMATE[K.STATE_ZONE[inp.state]][inp.season])
        if inp.irrigated:
            lo, hi = clim["rainfall"]
            clim["rainfall"] = (min(lo + 50, 280), min(hi + 60, 300))
        rng.update(clim)
    return rng


def _samples(inp: FarmInput, n: int, seed: int = 7) -> np.ndarray:
    gen = np.random.default_rng(seed)
    rng = _ranges(inp)
    cols = []
    for f in FEATURES:
        if f in inp.values:
            cols.append(np.full(n, inp.values[f]))
        else:
            lo, hi = rng[f]
            cols.append(gen.uniform(lo, hi, n))
    return np.column_stack(cols)


def _prior(crop: str, inp: FarmInput) -> tuple[float, float]:
    season_fit = K.SEASON_FIT[crop][inp.season] if inp.season else 1.0
    zone_fit = (K.ZONE_FIT.get(crop, {}).get(K.STATE_ZONE[inp.state], K.ZONE_FLOOR)
                if inp.state else 1.0)
    return season_fit, zone_fit


def _checks(crop: str, inp: FarmInput, point: dict) -> dict:
    """Simple yes/no reasons a farmer can see as icons."""
    prof = _profiles()[crop]
    season_fit, zone_fit = _prior(crop, inp)

    def inside(feats):
        ok = [prof[f]["low"] * 0.85 <= point[f] <= prof[f]["high"] * 1.15 for f in feats]
        return sum(ok) >= max(1, len(ok) - 1)

    return {
        "season": season_fit >= 0.5,
        "region": zone_fit >= 0.4,
        "soil": inside(["N", "P", "K", "ph"]),
        "water": inside(["rainfall", "humidity"]),
    }


def recommend(inp: FarmInput, top_k: int = 3) -> dict:
    inp = validate(inp)
    bundle = _bundle()
    model, classes = bundle["model"], bundle["classes"]
    expert = len(inp.values) == len(FEATURES)

    if expert:
        x = np.array([[inp.values[f] for f in FEATURES]])
        ml = model.predict_proba(x)[0]
        point = dict(inp.values)
        score = ml.copy()
        mode = "expert"
    else:
        X = _samples(inp, N_SAMPLES)
        ml = model.predict_proba(X).mean(axis=0)
        point = {f: round(float(v), 2) for f, v in zip(FEATURES, X.mean(axis=0))}
        priors = np.array([np.prod(_prior(c, inp)) for c in classes])
        score = np.power(ml + 1e-6, ML_WEIGHT) * priors
        mode = "farmer"

    score = score / score.sum()
    order = np.argsort(score)[::-1][:top_k]
    results = []
    for rank, i in enumerate(order, start=1):
        crop = classes[i]
        info = K.CROPS[crop]
        season_fit, zone_fit = _prior(crop, inp)
        results.append({
            "rank": rank,
            "crop": crop,
            "names": info["names"],
            "emoji": info["emoji"],
            "match": round(float(score[i]) * 100, 1),
            "model_probability": round(float(ml[i]) * 100, 1),
            "season_fit": season_fit,
            "region_fit": zone_fit,
            "water": info["water"],
            "days": info["days"],
            "msp": K.MSP.get(crop),
            "tip": info["tip"],
            "checks": _checks(crop, inp, point),
        })

    warnings = []
    if expert and inp.season and results[0]["season_fit"] < 0.5:
        warnings.append(f"{results[0]['names']['en']} is not usually sown in {inp.season}.")
    if expert and inp.state and results[0]["region_fit"] < 0.4:
        warnings.append(f"{results[0]['names']['en']} is uncommon in this region; check locally.")

    return {
        "mode": mode,
        "inputs_used": point,
        "known_values": sorted(inp.values),
        "zone": K.STATE_ZONE.get(inp.state) if inp.state else None,
        "recommendations": results,
        "warnings": warnings,
        "msp_note": K.MSP_NOTE,
    }
