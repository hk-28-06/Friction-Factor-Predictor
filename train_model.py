"""
============================================================
 TRAIN MODEL BUNDLE — Friction Factor Predictor
============================================================
Trains ML models on Nikuradse's 1933 sand-roughness pipe
friction dataset and saves a self-contained bundle (model +
metadata + feature engineering info) for the Streamlit app.

Run once locally / in CI:  python train_model.py
Produces: model/friction_model.joblib
"""

import json
import warnings

import joblib
import numpy as np
import pandas as pd
from sklearn.ensemble import ExtraTreesRegressor, RandomForestRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.model_selection import KFold, cross_val_score, train_test_split

from data_loader import load_nikuradse

warnings.filterwarnings("ignore")

FEATURES = ["Reynolds_Number", "Inverse_Roughness"]
TARGET = "Friction_Factor"
RANDOM_STATE = 42


def build_features(df: pd.DataFrame) -> pd.DataFrame:
    """Log-transform Reynolds number — it spans 4+ orders of
    magnitude, and tree models split more efficiently on it in log
    space, matching how the Moody chart itself is drawn (log-log)."""
    out = df.copy()
    out["Log_Reynolds"] = np.log10(out["Reynolds_Number"])
    return out


def main():
    df = load_nikuradse()
    print(f"Cleaned dataset shape: {df.shape}")

    df = build_features(df)
    X = df[["Log_Reynolds", "Inverse_Roughness"]]
    y = df[TARGET]

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=RANDOM_STATE
    )

    candidates = {
        "Random Forest": RandomForestRegressor(
            n_estimators=150, max_depth=12, random_state=RANDOM_STATE, n_jobs=-1
        ),
        "Extra Trees": ExtraTreesRegressor(
            n_estimators=150, max_depth=12, random_state=RANDOM_STATE, n_jobs=-1
        ),
    }

    results = []
    fitted = {}
    for name, model in candidates.items():
        model.fit(X_train, y_train)
        predictions = model.predict(X_test)
        mae = mean_absolute_error(y_test, predictions)
        rmse = np.sqrt(mean_squared_error(y_test, predictions))
        r2 = r2_score(y_test, predictions)
        cv_scores = cross_val_score(
            model, X, y, cv=KFold(5, shuffle=True, random_state=RANDOM_STATE), scoring="r2"
        )
        results.append(
            {
                "Model": name,
                "MAE": mae,
                "RMSE": rmse,
                "R2": r2,
                "CV_R2_mean": cv_scores.mean(),
                "CV_R2_std": cv_scores.std(),
            }
        )
        fitted[name] = model
        print(
            f"{name:<15} MAE={mae:.6f}  RMSE={rmse:.6f}  R2={r2:.6f}  "
            f"CV_R2={cv_scores.mean():.4f}±{cv_scores.std():.4f}"
        )

    # Extra Trees is the production model (best R^2, per user choice)
    best_name = "Extra Trees"
    best_model = fitted[best_name]

    # Refit best model on the FULL dataset for production use
    best_model.fit(X, y)

    bundle = {
        "model": best_model,
        "model_name": best_name,
        "features": ["Log_Reynolds", "Inverse_Roughness"],
        "target": TARGET,
        "roughness_levels": sorted(df["Inverse_Roughness"].unique().tolist()),
        "training_ranges": {
            "Reynolds_Number": [float(df["Reynolds_Number"].min()), float(df["Reynolds_Number"].max())],
            "Inverse_Roughness": [float(df["Inverse_Roughness"].min()), float(df["Inverse_Roughness"].max())],
        },
        "metrics": results,
        "n_samples": len(df),
    }

    import os

    os.makedirs("model", exist_ok=True)
    joblib.dump(bundle, "model/friction_model.joblib")

    with open("model/metrics.json", "w") as f:
        json.dump(
            {
                "model_name": best_name,
                "n_samples": len(df),
                "metrics": results,
                "roughness_levels": bundle["roughness_levels"],
            },
            f,
            indent=2,
        )

    print(f"\nSaved bundle -> model/friction_model.joblib  ({best_name})")


if __name__ == "__main__":
    main()
