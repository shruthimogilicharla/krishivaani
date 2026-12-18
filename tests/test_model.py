"""Model quality tests: the trained Random Forest must be accurate on unseen data."""
import json
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
import pytest
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split

ROOT = Path(__file__).resolve().parents[1]
FEATURES = ["N", "P", "K", "temperature", "humidity", "ph", "rainfall"]


@pytest.fixture(scope="module")
def data():
    return pd.read_csv(ROOT / "data" / "crop_recommendation.csv")


@pytest.fixture(scope="module")
def bundle():
    return joblib.load(ROOT / "models" / "crop_model.joblib")


def test_dataset_is_clean_and_balanced(data):
    assert list(data.columns) == FEATURES + ["label"]
    assert data.isna().sum().sum() == 0
    assert data["label"].nunique() == 22
    assert data["label"].value_counts().min() == data["label"].value_counts().max() == 100


def test_saved_model_has_expected_shape(bundle):
    assert bundle["features"] == FEATURES
    assert len(bundle["classes"]) == 22


def test_holdout_accuracy_is_high(data):
    X, y = data[FEATURES].values, data["label"].values
    X_tr, X_te, y_tr, y_te = train_test_split(X, y, test_size=0.2, stratify=y, random_state=42)
    model = RandomForestClassifier(n_estimators=200, random_state=42, n_jobs=-1).fit(X_tr, y_tr)
    acc = (model.predict(X_te) == y_te).mean()
    assert acc >= 0.97, f"held-out accuracy dropped to {acc:.3f}"


def test_metrics_file_reports_good_scores():
    m = json.loads((ROOT / "models" / "metrics.json").read_text())
    assert m["test_accuracy"] >= 0.97
    assert m["test_macro_f1"] >= 0.97
    assert m["test_top3_accuracy"] >= 0.99


@pytest.mark.parametrize("crop", sorted(pd.read_csv(ROOT / "data" / "crop_recommendation.csv")["label"].unique()))
def test_each_crop_typical_conditions_predict_that_crop(bundle, data, crop):
    typical = data[data["label"] == crop][FEATURES].median().values.reshape(1, -1)
    assert bundle["model"].predict(typical)[0] == crop


def test_probabilities_are_valid(bundle, data):
    proba = bundle["model"].predict_proba(data[FEATURES].values[:50])
    assert np.allclose(proba.sum(axis=1), 1.0)
    assert (proba >= 0).all()
