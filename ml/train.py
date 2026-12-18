"""Train and evaluate the KrishiVaani crop model.

Compares several classifiers with stratified 5-fold cross-validation, keeps the
best one, checks it on a held-out test split, and saves:
  models/crop_model.joblib   - fitted model + feature order + class names
  models/metrics.json        - accuracy, macro-F1, per-crop report, CV scores
  models/crop_profiles.json  - per-crop ideal ranges (5th-95th percentile),
                               used to explain each recommendation

Run:  python ml/train.py
"""
from __future__ import annotations

import json
import time
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.ensemble import ExtraTreesClassifier, RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, classification_report, f1_score
from sklearn.model_selection import StratifiedKFold, cross_val_score, train_test_split
from sklearn.neighbors import KNeighborsClassifier
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "crop_recommendation.csv"
MODELS = ROOT / "models"
FEATURES = ["N", "P", "K", "temperature", "humidity", "ph", "rainfall"]
SEED = 42


def load_data() -> pd.DataFrame:
    df = pd.read_csv(DATA)
    missing = set(FEATURES + ["label"]) - set(df.columns)
    if missing:
        raise ValueError(f"dataset is missing columns: {missing}")
    df = df.dropna().drop_duplicates()
    return df


def candidates() -> dict:
    return {
        "random_forest": RandomForestClassifier(
            n_estimators=200, min_samples_leaf=1, random_state=SEED, n_jobs=-1
        ),
        "extra_trees": ExtraTreesClassifier(n_estimators=200, random_state=SEED, n_jobs=-1),
        "knn": make_pipeline(StandardScaler(), KNeighborsClassifier(n_neighbors=7)),
        "logistic_regression": make_pipeline(
            StandardScaler(), LogisticRegression(max_iter=2000)
        ),
    }


def crop_profiles(df: pd.DataFrame) -> dict:
    out = {}
    for crop, g in df.groupby("label"):
        out[crop] = {
            f: {
                "low": round(float(g[f].quantile(0.05)), 2),
                "high": round(float(g[f].quantile(0.95)), 2),
                "mean": round(float(g[f].mean()), 2),
            }
            for f in FEATURES
        }
    return out


def main() -> None:
    t0 = time.time()
    df = load_data()
    X, y = df[FEATURES].values, df["label"].values
    X_tr, X_te, y_tr, y_te = train_test_split(
        X, y, test_size=0.2, stratify=y, random_state=SEED
    )

    cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=SEED)
    cv_results = {}
    for name, model in candidates().items():
        scores = cross_val_score(model, X_tr, y_tr, cv=cv, scoring="accuracy", n_jobs=1)
        cv_results[name] = {"mean": round(float(scores.mean()), 4), "std": round(float(scores.std()), 4)}
        print(f"{name:22s} CV accuracy {scores.mean():.4f} +/- {scores.std():.4f}")

    best_name = max(cv_results, key=lambda k: cv_results[k]["mean"])
    # Prefer the random forest when it is within 0.5% of the best: it gives
    # well-calibrated class probabilities, which the farmer mode relies on.
    if cv_results["random_forest"]["mean"] >= cv_results[best_name]["mean"] - 0.005:
        best_name = "random_forest"
    model = candidates()[best_name].fit(X_tr, y_tr)
    pred = model.predict(X_te)
    acc = accuracy_score(y_te, pred)
    f1 = f1_score(y_te, pred, average="macro")
    top3 = float(np.mean([
        y_te[i] in model.classes_[np.argsort(p)[-3:]]
        for i, p in enumerate(model.predict_proba(X_te))
    ]))
    print(f"chosen: {best_name} | test accuracy {acc:.4f} | macro-F1 {f1:.4f} | top-3 {top3:.4f}")

    # Refit on all data for the shipped model.
    final = candidates()[best_name].fit(X, y)
    importances = {}
    if hasattr(final, "feature_importances_"):
        importances = {f: round(float(v), 4) for f, v in zip(FEATURES, final.feature_importances_)}

    MODELS.mkdir(exist_ok=True)
    joblib.dump({"model": final, "features": FEATURES, "classes": list(final.classes_)},
                MODELS / "crop_model.joblib", compress=3)
    metrics = {
        "dataset_rows": int(len(df)),
        "n_crops": int(df["label"].nunique()),
        "chosen_model": best_name,
        "cv_accuracy": cv_results,
        "test_accuracy": round(acc, 4),
        "test_macro_f1": round(f1, 4),
        "test_top3_accuracy": round(top3, 4),
        "feature_importance": importances,
        "per_crop": classification_report(y_te, pred, output_dict=True, zero_division=0),
        "train_seconds": round(time.time() - t0, 1),
    }
    (MODELS / "metrics.json").write_text(json.dumps(metrics, indent=2))
    (MODELS / "crop_profiles.json").write_text(json.dumps(crop_profiles(df), indent=2))
    print("saved models/crop_model.joblib, metrics.json, crop_profiles.json")


if __name__ == "__main__":
    main()
