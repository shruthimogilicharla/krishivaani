"""Recommender tests: farmer mode, expert mode and input validation."""
import pytest

from app import knowledge as K
from app.recommender import FarmInput, InputError, recommend

# Realistic farmer scenarios -> a crop that local agronomists would expect in the top 3.
SCENARIOS = [
    ("west_bengal", "kharif", "alluvial", False, "rice"),
    ("west_bengal", "kharif", "alluvial", False, "jute"),
    ("assam", "kharif", "alluvial", False, "rice"),
    ("maharashtra", "kharif", "black", False, "cotton"),
    ("telangana", "kharif", "black", False, "cotton"),
    ("madhya_pradesh", "rabi", "black", False, "chickpea"),
    ("punjab", "rabi", "alluvial", True, "chickpea"),
    ("bihar", "rabi", "alluvial", False, "lentil"),
    ("rajasthan", "kharif", "sandy", False, "mothbeans"),
    ("kerala", "kharif", "laterite", False, "coconut"),
    ("himachal_pradesh", "kharif", "mountain", False, "apple"),
    ("punjab", "kharif", "alluvial", True, "rice"),
    ("andhra_pradesh", "kharif", "red", False, "pigeonpeas"),
]


@pytest.mark.parametrize("state,season,soil,irrigated,expected", SCENARIOS)
def test_farmer_mode_scenarios(state, season, soil, irrigated, expected):
    res = recommend(FarmInput(state=state, season=season, soil=soil, irrigated=irrigated))
    top3 = [r["crop"] for r in res["recommendations"]]
    assert res["mode"] == "farmer"
    assert expected in top3, f"{expected} not in {top3}"


@pytest.mark.parametrize("state", sorted(K.STATE_ZONE))
@pytest.mark.parametrize("season", K.SEASONS)
def test_every_state_and_season_gives_three_valid_crops(state, season):
    res = recommend(FarmInput(state=state, season=season))
    recs = res["recommendations"]
    assert len(recs) == 3
    assert len({r["crop"] for r in recs}) == 3
    assert all(r["crop"] in K.CROPS for r in recs)
    assert recs[0]["match"] >= recs[1]["match"] >= recs[2]["match"] > 0


@pytest.mark.parametrize("soil", K.SOILS)
def test_every_soil_type_works(soil):
    res = recommend(FarmInput(state="karnataka", season="kharif", soil=soil))
    assert len(res["recommendations"]) == 3


def test_seasonal_crops_respect_season():
    rabi = [r["crop"] for r in recommend(FarmInput(state="madhya_pradesh", season="rabi", soil="black"))["recommendations"]]
    kharif = [r["crop"] for r in recommend(FarmInput(state="madhya_pradesh", season="kharif", soil="black"))["recommendations"]]
    assert "chickpea" in rabi and "chickpea" not in kharif
    assert "cotton" not in rabi


def test_expert_mode_matches_lab_values():
    vals = {"N": 90, "P": 42, "K": 43, "temperature": 20.9, "humidity": 82.0, "ph": 6.5, "rainfall": 202.9}
    res = recommend(FarmInput(values=vals))
    assert res["mode"] == "expert"
    assert res["recommendations"][0]["crop"] == "rice"


def test_partial_soil_card_values_are_used():
    res = recommend(FarmInput(state="maharashtra", season="kharif", soil="unknown",
                              values={"N": 120, "P": 46, "K": 20, "ph": 6.9}))
    assert res["mode"] == "farmer"
    assert set(res["known_values"]) == {"N", "P", "K", "ph"}
    assert res["inputs_used"]["N"] == 120
    assert res["recommendations"][0]["crop"] == "cotton"


def test_results_are_deterministic():
    a = recommend(FarmInput(state="gujarat", season="kharif", soil="black"))
    b = recommend(FarmInput(state="gujarat", season="kharif", soil="black"))
    assert a == b


def test_irrigation_raises_water_available():
    dry = recommend(FarmInput(state="punjab", season="rabi", soil="alluvial", irrigated=False))
    wet = recommend(FarmInput(state="punjab", season="rabi", soil="alluvial", irrigated=True))
    assert wet["inputs_used"]["rainfall"] > dry["inputs_used"]["rainfall"]


def test_response_has_msp_and_names_in_four_languages():
    rec = recommend(FarmInput(state="west_bengal", season="kharif", soil="alluvial"))["recommendations"][0]
    assert rec["crop"] == "rice" and rec["msp"] == 2441
    assert set(rec["names"]) == {"en", "hi", "te", "bn"}
    assert set(rec["checks"]) == {"season", "region", "soil", "water"}


def test_top_k_parameter():
    assert len(recommend(FarmInput(state="bihar", season="rabi"), top_k=5)["recommendations"]) == 5


def test_state_names_are_normalised():
    res = recommend(FarmInput(state="West Bengal", season="KHARIF", soil="Alluvial"))
    assert res["zone"] == "east_humid"


@pytest.mark.parametrize("kwargs,msg", [
    ({"state": "atlantis", "season": "kharif"}, "Unknown state"),
    ({"state": "bihar", "season": "monsoon"}, "Season must be"),
    ({"state": "bihar", "season": "rabi", "soil": "purple"}, "Soil must be"),
    ({"state": "bihar"}, "Give state and season"),
    ({}, "Give state and season"),
    ({"state": "bihar", "season": "rabi", "values": {"ph": 15}}, "between"),
    ({"state": "bihar", "season": "rabi", "values": {"N": -4}}, "between"),
    ({"state": "bihar", "season": "rabi", "values": {"humidity": "wet"}}, "must be a number"),
    ({"state": "bihar", "season": "rabi", "values": {"N": float("nan")}}, "finite"),
    ({"state": "bihar", "season": "rabi", "values": {"zinc": 3}}, "Unknown field"),
])
def test_bad_inputs_are_rejected_clearly(kwargs, msg):
    with pytest.raises(InputError, match=msg):
        recommend(FarmInput(**kwargs))


def test_empty_values_are_ignored():
    res = recommend(FarmInput(state="bihar", season="rabi", values={"N": "", "P": None}))
    assert res["known_values"] == []
