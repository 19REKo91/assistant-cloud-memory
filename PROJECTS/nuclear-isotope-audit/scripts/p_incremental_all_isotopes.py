#!/usr/bin/env python3
"""Grouped held-out test of Binary Box coordinates P and n on AME2020 nuclides.

Inputs are the two CSV files produced by the AME2020 full isotope audit:
- ame2020_all_nuclide_box_positions.csv
- ame2020_nubase2020_ground_state_crosswalk.csv

The test is descriptive/predictive only. It does not establish a physical mechanism.
"""
from __future__ import annotations
import argparse
import json
import re
from pathlib import Path

import numpy as np
import pandas as pd
import sklearn
from sklearn.model_selection import GroupKFold
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import log_loss, brier_score_loss, roc_auc_score

SEEDS = (13, 29, 47)
BASE_FEATURES = (
    "Z", "N", "Z2", "N2", "ZN", "evenZ", "evenN", "dZmagic", "dNmagic"
)
MODELS = {
    "base": BASE_FEATURES,
    "base_plus_P": BASE_FEATURES + ("P",),
    "base_plus_n": BASE_FEATURES + ("n",),
    "base_plus_P_and_n": BASE_FEATURES + ("P", "n"),
}
NUMERIC_HALF_LIFE = re.compile(
    r"^\\s*[+-]?(?:\\d+(?:\\.\\d*)?|\\.\\d+)(?:[Ee][+-]?\\d+)?\\s*$"
)


def as_bool(series: pd.Series) -> pd.Series:
    if series.dtype == bool:
        return series
    return series.astype(str).str.strip().str.lower().isin({"true", "1", "yes"})


def prepare_data(positions_path: Path, crosswalk_path: Path) -> pd.DataFrame:
    pos = pd.read_csv(positions_path)
    cross = pd.read_csv(crosswalk_path)
    data = pos.merge(
        cross[["Z", "A", "is_stable_by_NUBASE"]],
        on=["Z", "A"], how="left", validate="one_to_one"
    )
    if data["is_stable_by_NUBASE"].isna().any():
        raise ValueError("Some AME nuclides lack a NUBASE ground-state classification")
    data["stable"] = as_bool(data["is_stable_by_NUBASE"]).astype(int)
    data["AME_mass_estimated"] = as_bool(data["AME_mass_estimated"])
    data["evenZ"] = (data["Z"] % 2 == 0).astype(int)
    data["evenN"] = (data["N"] % 2 == 0).astype(int)
    magic_z = np.array([2, 8, 20, 28, 50, 82])
    magic_n = np.array([2, 8, 20, 28, 50, 82, 126, 184])
    data["dZmagic"] = [int(np.min(np.abs(magic_z - z))) for z in data["Z"]]
    data["dNmagic"] = [int(np.min(np.abs(magic_n - n))) for n in data["N"]]
    data["Z2"] = data["Z"] ** 2
    data["N2"] = data["N"] ** 2
    data["ZN"] = data["Z"] * data["N"]
    data["P"] = data["P_percent"]
    return data


def evaluate(data: pd.DataFrame, features: tuple[str, ...], seed: int) -> tuple[float, float, float]:
    x = data.loc[:, features].astype(float).to_numpy()
    y = data["stable"].to_numpy()
    groups = data["Z"].to_numpy()
    splitter = GroupKFold(n_splits=5, shuffle=True, random_state=seed)
    truth, probability = [], []
    for train_idx, test_idx in splitter.split(x, y, groups):
        model = make_pipeline(
            StandardScaler(),
            LogisticRegression(C=1.0, max_iter=5000)
        )
        model.fit(x[train_idx], y[train_idx])
        probability.extend(model.predict_proba(x[test_idx])[:, 1])
        truth.extend(y[test_idx])
    return (
        float(log_loss(truth, probability)),
        float(brier_score_loss(truth, probability)),
        float(roc_auc_score(truth, probability)),
    )


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--positions", required=True, type=Path)
    parser.add_argument("--crosswalk", required=True, type=Path)
    parser.add_argument("--out-dir", required=True, type=Path)
    args = parser.parse_args()
    args.out_dir.mkdir(parents=True, exist_ok=True)

    data = prepare_data(args.positions, args.crosswalk)
    strict_half_life = (
        data["NUBASE_half_life_text"].astype(str).str.strip().eq("stbl")
        | data["NUBASE_half_life_text"].astype(str).str.match(NUMERIC_HALF_LIFE)
    )
    cohorts = {
        "all_numeric_3557": data,
        "nonestimated_2549": data.loc[~data["AME_mass_estimated"]].copy(),
        "strict_2519": data.loc[(~data["AME_mass_estimated"]) & strict_half_life].copy(),
    }

    rows = []
    summary = {
        "method": "5-fold GroupKFold by Z; seeds 13,29,47; StandardScaler fit on training folds; LogisticRegression L2 C=1",
        "features_base": list(BASE_FEATURES),
        "models": {name: list(features) for name, features in MODELS.items()},
        "sklearn_version": sklearn.__version__,
        "cohorts": {},
    }
    for cohort_name, cohort in cohorts.items():
        cohort_result = {
            "n": int(len(cohort)),
            "elements": int(cohort["Z"].nunique()),
            "stable": int(cohort["stable"].sum()),
            "unstable": int((1 - cohort["stable"]).sum()),
            "models": {},
        }
        for model_name, features in MODELS.items():
            runs = np.asarray([evaluate(cohort, features, seed) for seed in SEEDS])
            mean = runs.mean(axis=0)
            sd = runs.std(axis=0, ddof=1)
            values = {
                "log_loss_mean": float(mean[0]), "log_loss_sd": float(sd[0]),
                "brier_mean": float(mean[1]), "brier_sd": float(sd[1]),
                "roc_auc_mean": float(mean[2]), "roc_auc_sd": float(sd[2]),
                "runs": runs.tolist(),
            }
            cohort_result["models"][model_name] = values
            rows.append({
                "cohort": cohort_name, "n": len(cohort),
                "elements": cohort["Z"].nunique(), "stable": int(cohort["stable"].sum()),
                "model": model_name,
                "log_loss_mean": mean[0], "log_loss_sd": sd[0],
                "brier_mean": mean[1], "brier_sd": sd[1],
                "roc_auc_mean": mean[2], "roc_auc_sd": sd[2],
            })
        summary["cohorts"][cohort_name] = cohort_result

    pd.DataFrame(rows).to_csv(args.out_dir / "p_incremental_all_isotopes_metrics.csv", index=False)
    (args.out_dir / "p_incremental_all_isotopes_summary.json").write_text(
        json.dumps(summary, indent=2), encoding="utf-8"
    )
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
