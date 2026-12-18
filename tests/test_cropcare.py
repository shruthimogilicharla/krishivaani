"""Crop plan tests: varieties, life-cycle dates, pest calendar, harvest, pesticide safety."""
import re
from datetime import date

import pytest

from app import cropcare as cc
from app import knowledge as K

SOW = date(2026, 6, 20)

# Pesticides banned in India, or banned/restricted for some crops (S.O. 4294(E), 2023 and earlier orders).
# None of these may ever appear in our advice.
BANNED = ["endosulfan", "monocrotophos", "methyl parathion", "phorate", "triazophos", "dichlorvos", "carbaryl",
          "dicofol", "dinocap", "methomyl", "chlorpyrifos", "carbofuran", "malathion", "quinalphos", "dimethoate",
          "phosphamidon", "lindane", "aldrin", "dieldrin", "ddt", "benomyl", "streptocycline"]


def all_text():
    parts = []
    for crop in cc.C.values():
        for p in crop["pests"]:
            parts += [p["ipm"], p["chemical"], p["signs"]]
        parts += [s[3] for s in crop["stages"]]
    return " ".join(parts + cc.SAFETY).lower()


def test_every_recommendable_crop_has_a_plan():
    assert set(cc.C) == set(K.CROPS)


@pytest.mark.parametrize("crop", sorted(cc.C))
@pytest.mark.parametrize("season", ["kharif", "rabi", "zaid"])
def test_plan_structure(crop, season):
    p = cc.build_plan(crop, "east_humid", season, False, SOW, today=date(2026, 7, 15))
    assert p["variety"]["name"]
    assert p["stages"][0]["start"] == SOW.isoformat()
    assert p["stages"][-1]["key"] == "harvest"
    starts = [s["start"] for s in p["stages"]]
    assert starts == sorted(starts), "stages must be in time order"
    assert all(s["start"] <= s["end"] for s in p["stages"])
    assert sum(s["current"] for s in p["stages"]) <= 1
    assert p["harvest"]["from"] <= p["harvest"]["to"]
    assert p["harvest"]["from"] > SOW.isoformat()
    assert p["pests"], "every crop needs at least one pest or disease to watch"
    for x in p["pests"]:
        assert x["ipm"] and x["chemical"] and x["signs"]
        assert SOW.isoformat() <= x["watch_from"] <= x["watch_to"]
    assert p["kcc"] == "1800-180-1551"


def test_no_banned_pesticide_is_ever_recommended():
    text = all_text()
    found = [b for b in BANNED if re.search(r"\b" + re.escape(b) + r"\b", text)]
    assert found == [], f"banned pesticides found in advice: {found}"


def test_every_chemical_step_is_conditional_or_points_to_experts():
    for crop in cc.C.values():
        for p in crop["pests"]:
            c = p["chemical"].lower()
            assert any(w in c for w in ("only", "if", "at first", "as per", "label", "kvk", "no cure", "no spray",
                                         "not usually", "board", "at panicle", "from green", "before", "at early",
                                         "sprayed", "trained", "into the whorl", "wettable", "at the base")), c


def test_harvest_timing_follows_variety_duration():
    short = cc.build_plan("rice", "central_deccan", "rabi", True, SOW)  # MTU 1010 / IR 64, ~120 days
    long_ = cc.build_plan("rice", "east_humid", "kharif", False, SOW)   # Swarna family, 145 days
    assert short["duration_days"] < long_["duration_days"]
    assert short["harvest"]["from"] < long_["harvest"]["from"]


@pytest.mark.parametrize("crop,zone,season,irrigated,expected", [
    ("rice", "east_humid", "kharif", False, "Swarna"),
    ("rice", "nw_plains", "kharif", True, "Pusa Basmati 1121"),
    ("rice", "central_deccan", "rabi", True, "MTU 1010"),
    ("chickpea", "central_deccan", "rabi", False, "JG 11"),
    ("chickpea", "nw_plains", "rabi", True, "Pusa 372"),
    ("mungbean", "nw_plains", "zaid", True, "IPM 02-3"),
    ("mothbeans", "arid", "kharif", False, "RMO 40"),
    ("jute", "east_humid", "kharif", False, "JRO 204"),
    ("apple", "himalayan", None, True, "Royal Delicious"),
])
def test_variety_choice(crop, zone, season, irrigated, expected):
    best = cc.pick_variety(crop, zone, season, irrigated)[0]
    assert expected in best["name"]
    assert best["why"], "a reason must be shown to the farmer"


def test_current_stage_is_marked():
    p = cc.build_plan("rice", "east_humid", "kharif", False, SOW, today=date(2026, 8, 10))
    cur = [s["key"] for s in p["stages"] if s["current"]]
    assert cur == ["tillering"]


def test_unknown_crop_raises():
    with pytest.raises(KeyError):
        cc.build_plan("dragonfruit", None, None, False, SOW)
