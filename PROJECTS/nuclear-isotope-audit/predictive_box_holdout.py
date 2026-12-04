#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Grouped holdout test: do binary-box coordinates add predictive value for nuclear half-life?"""
from __future__ import annotations

import math
import re
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
OUT = HERE / "outputs"
SOURCE = OUT / "isotope_cumulative_steps_all.csv"
BRICK_CANDIDATES = (0.012, 0.016, 0.020)
N_SPLITS = 30
TEST_ELEMENT_FRACTION = 0.25
RIDGE_LAMBDA = 0.05
SEED_BASE = 20261204

UNIT_SECONDS = {
    "ys": 1e-24, "zs": 1e-21, "as": 1e-18, "fs": 1e-15,
    "ps": 1e-12, "ns": 1e-9, "us": 1e-6, "µs": 1e-6,
    "μs": 1e-6, "ms": 1e-3, "s": 1.0, "sec": 1.0,
    "m": 60.0, "min": 60.0, "h": 3600.0, "d": 86400.0,
    "y": 365.25 * 86400.0, "yr": 365.25 * 86400.0,
    "ky": 1e3 * 365.25 * 86400.0, "my": 1e6 * 365.25 * 86400.0,
    "gy": 1e9 * 365.25 * 86400.0, "ty": 1e12 * 365.25 * 86400.0,
    "py": 1e15 * 365.25 * 86400.0, "ey": 1e18 * 365.25 * 86400.0,
    "zy": 1e21 * 365.25 * 86400.0, "yy": 1e24 * 365.25 * 86400.0,
}
NUMERIC = re.compile(r"[-+]?(?:\d+(?:\.\d*)?|\.\d+)(?:e[-+]?\d+)?$", re.I)


def half_life_seconds(text, unit):
    t = "" if pd.isna(text) else str(text).strip().lower()
    u = "" if pd.isna(unit) else str(unit).strip().lower()
    if t in {"stbl", "stable"}:
        return math.inf
    if not NUMERIC.fullmatch(t) or u not in UNIT_SECONDS:
        return math.nan
    value = float(t)
    return value * UNIT_SECONDS[u] if value > 0 else math.nan


def load_data():
    if not SOURCE.exists():
        raise FileNotFoundError(f"Missing source table: {SOURCE}")
    f = pd.read_csv(SOURCE, low_memory=False)
    for col in ("Ground_state_candidate", "AME_match"):
        f[col] = f[col].astype("string").str.lower().isin(["true", "1", "yes"])
    f = f[f["Ground_state_candidate"] & f["AME_match"]].copy()
    f = f[f["Quality_class"].astype("string").str.lower().eq("clean")].copy()

    f["half_life_seconds"] = [
        half_life_seconds(t, u) for t, u in zip(f["Half_life_text"], f["Half_life_unit"])
    ]
    f = f[np.isfinite(f["half_life_seconds"]) & (f["half_life_seconds"] > 0)].copy()

    for col in ("Z", "N", "A", "AME_atomic_mass_u"):
        f[col] = pd.to_numeric(f[col], errors="coerce")
    f = f.dropna(subset=["Z", "N", "A", "AME_atomic_mass_u"])
    f = f[(f["Z"] > 0) & (f["N"] >= 0) & (f["A"] > 0) & (f["AME_atomic_mass_u"] > 0)].copy()

    f["Z"] = f["Z"].astype(int)
    f["N"] = f["N"].astype(int)
    f["A"] = f["A"].astype(int)
    f["M"] = f["AME_atomic_mass_u"].astype(float)
    f["target_log10_half_life_s"] = np.log10(f["half_life_seconds"].astype(float))

    pair = np.where(
        (f["Z"] % 2 == 0) & (f["N"] % 2 == 0), 1.0,
        np.where((f["Z"] % 2 == 1) & (f["N"] % 2 == 1), -1.0, 0.0)
    )
    a = f["A"].to_numpy(float)
    z = f["Z"].to_numpy(float)
    n = f["N"].to_numpy(float)
    f["base_features"] = list(zip(
        z, n, a, (n-z)**2/a, z*(z-1)/np.cbrt(a), pair
    ))
    return f.reset_index(drop=True)


def box_coordinates(mass, brick):
    index = math.floor(math.log2(float(mass) / brick))
    lower = brick * (2 ** index)
    position = (float(mass) - lower) / lower
    return index, lower, position


def box_feature_vector(row, brick, levels):
    index, _, position = box_coordinates(row.M, brick)
    return [v for k in levels for v in (1.0 if index == k else 0.0,
                                        position if index == k else 0.0)]


def equal_or_quantile_features(train_m, values, mode, n_bins=8):
    train_m = np.asarray(train_m, dtype=float)
    values = np.asarray(values, dtype=float)
    if mode == "equal":
        edges = np.linspace(float(train_m.min()), float(train_m.max()), n_bins + 1)
    elif mode == "quantile":
        edges = np.unique(np.quantile(train_m, np.linspace(0, 1, n_bins + 1)))
        if len(edges) < 3:
            edges = np.linspace(float(train_m.min()), float(train_m.max()), n_bins + 1)
    else:
        raise ValueError(mode)
    actual_bins = len(edges) - 1
    indices = np.searchsorted(edges[1:-1], values, side="right")
    indices = np.clip(indices, 0, actual_bins - 1)
    width = edges[indices + 1] - edges[indices]
    width[width == 0] = 1.0
    position = np.clip((values - edges[indices]) / width, 0.0, 1.0)
    out = np.zeros((len(values), actual_bins * 2), dtype=float)
    out[np.arange(len(values)), indices * 2] = 1.0
    out[np.arange(len(values)), indices * 2 + 1] = position
    return out


def build_features(train, test, mode, brick=0.016):
    x_train = np.asarray(list(train["base_features"]), dtype=float)
    x_test = np.asarray(list(test["base_features"]), dtype=float)

    if mode in {"raw", "raw_box", "raw_equal", "raw_quantile"}:
        m_train = train["M"].to_numpy(float)
        m_test = test["M"].to_numpy(float)
        x_train = np.column_stack([x_train, m_train, m_train**2])
        x_test = np.column_stack([x_test, m_test, m_test**2])

    if mode in {"box_only", "raw_box"}:
        # Define the feature schema from training data only.
        # A test-only box index is intentionally represented by an all-zero
        # box block (unseen category); test masses never create new columns.
        levels = sorted({
            box_coordinates(m, brick)[0]
            for m in train["M"].to_numpy(float)
        })
        b_train = np.asarray([box_feature_vector(r, brick, levels) for r in train.itertuples()], dtype=float)
        b_test = np.asarray([box_feature_vector(r, brick, levels) for r in test.itertuples()], dtype=float)
        x_train = np.column_stack([x_train, b_train])
        x_test = np.column_stack([x_test, b_test])

    if mode in {"raw_equal", "raw_quantile"}:
        bin_mode = "equal" if mode == "raw_equal" else "quantile"
        # Match the control's number of bins to the training-fold binary-box
        # schema. This prevents the binary model from gaining extra degrees
        # of freedom merely because it uses more occupied mass intervals.
        matched_n_bins = len({
            box_coordinates(m, 0.016)[0]
            for m in train["M"].to_numpy(float)
        })
        b_train = equal_or_quantile_features(
            train["M"].to_numpy(float), train["M"].to_numpy(float),
            bin_mode, n_bins=matched_n_bins
        )
        b_test = equal_or_quantile_features(
            train["M"].to_numpy(float), test["M"].to_numpy(float),
            bin_mode, n_bins=matched_n_bins
        )
        x_train = np.column_stack([x_train, b_train])
        x_test = np.column_stack([x_test, b_test])

    return x_train, x_test


def fit_score(train, test, mode, brick=0.016):
    x_train, x_test = build_features(train, test, mode, brick)
    y_train = train["target_log10_half_life_s"].to_numpy(float)
    y_test = test["target_log10_half_life_s"].to_numpy(float)

    means = x_train.mean(axis=0)
    scales = x_train.std(axis=0)
    scales[scales == 0] = 1.0
    x_train = (x_train - means) / scales
    x_test = (x_test - means) / scales

    x_train = np.column_stack([np.ones(len(x_train)), x_train])
    x_test = np.column_stack([np.ones(len(x_test)), x_test])
    gram = x_train.T @ x_train
    penalty = np.eye(gram.shape[0]) * RIDGE_LAMBDA
    penalty[0, 0] = 0.0
    beta = np.linalg.solve(gram + penalty, x_train.T @ y_train)

    error = y_test - x_test @ beta
    mae = float(np.mean(np.abs(error)))
    rmse = float(np.sqrt(np.mean(error**2)))
    total = float(np.sum((y_test - y_test.mean())**2))
    r2 = float(1.0 - np.sum(error**2) / total) if total > 0 else math.nan
    return {"MAE_log10_s": mae, "RMSE_log10_s": rmse, "R2": r2,
            "Train_records": len(train), "Test_records": len(test)}


def summarize(scores):
    frame = pd.DataFrame(scores)
    rows = []
    for model, g in frame.groupby("Model", sort=False):
        rows.append({
            "Model": model, "Splits": len(g),
            "Median_MAE_log10_s": g["MAE_log10_s"].median(),
            "Mean_MAE_log10_s": g["MAE_log10_s"].mean(),
            "Min_MAE_log10_s": g["MAE_log10_s"].min(),
            "Max_MAE_log10_s": g["MAE_log10_s"].max(),
            "Median_RMSE_log10_s": g["RMSE_log10_s"].median(),
            "Median_R2": g["R2"].median(),
        })
    return pd.DataFrame(rows).sort_values("Median_MAE_log10_s")


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    data = load_data()
    elements = np.array(sorted(data["Z"].unique()))
    models = [
        ("baseline", "base", None),
        ("raw_mass_M_M2", "raw", None),
        ("box_only_b_0p016", "box_only", 0.016),
        ("box_only_b_0p012", "box_only", 0.012),
        ("box_only_b_0p020", "box_only", 0.020),
        ("raw_plus_box_b_0p016", "raw_box", 0.016),
        ("raw_plus_box_b_0p012", "raw_box", 0.012),
        ("raw_plus_box_b_0p020", "raw_box", 0.020),
        ("raw_plus_equal_width_matched_bins", "raw_equal", None),
        ("raw_plus_quantile_matched_bins", "raw_quantile", None),
    ]

    score_rows = []
    for split in range(N_SPLITS):
        rng = np.random.default_rng(SEED_BASE + split)
        shuffled = rng.permutation(elements)
        n_test_elements = max(1, int(round(TEST_ELEMENT_FRACTION * len(shuffled))))
        test_z = set(shuffled[:n_test_elements].tolist())
        train = data[~data["Z"].isin(test_z)].copy()
        test = data[data["Z"].isin(test_z)].copy()
        if len(train) < 100 or len(test) < 20:
            raise RuntimeError("Grouped holdout produced too few records.")
        for label, mode, brick in models:
            metrics = fit_score(train, test, mode, brick or 0.016)
            score_rows.append({"Split": split + 1, "Model": label, **metrics})

    per_split = pd.DataFrame(score_rows)
    per_split.to_csv(OUT / "predictive_box_holdout_per_split.csv", index=False)
    summary = summarize(score_rows)
    summary.to_csv(OUT / "predictive_box_holdout_summary.csv", index=False)

    pivot = per_split.pivot(index="Split", columns="Model", values="MAE_log10_s")
    baseline = pivot["baseline"]
    raw = pivot["raw_mass_M_M2"]
    gain_rows = []
    for model in pivot.columns:
        if model in {"baseline", "raw_mass_M_M2"}:
            continue
        d_base = baseline - pivot[model]
        d_raw = raw - pivot[model]
        gain_rows.append({
            "Model": model,
            "Improved_vs_baseline_splits": int((d_base > 0).sum()),
            "Worsened_vs_baseline_splits": int((d_base < 0).sum()),
            "Mean_gain_vs_baseline_log10_s": d_base.mean(),
            "Median_gain_vs_baseline_log10_s": d_base.median(),
            "Improved_vs_raw_mass_splits": int((d_raw > 0).sum()),
            "Worsened_vs_raw_mass_splits": int((d_raw < 0).sum()),
            "Mean_gain_vs_raw_mass_log10_s": d_raw.mean(),
            "Median_gain_vs_raw_mass_log10_s": d_raw.median(),
        })
    gains = pd.DataFrame(gain_rows)
    gains.to_csv(OUT / "predictive_box_holdout_paired_gains.csv", index=False)

    # A dyadic box's boundaries and within-box position are invariant under b -> 2^k b.
    invariant = []
    for mass in data["M"].to_numpy(float):
        coords = [box_coordinates(mass, b) for b in (0.004, 0.008, 0.016, 0.032, 0.064)]
        lowers = [x[1] for x in coords]
        positions = [x[2] for x in coords]
        invariant.append(max(lowers) - min(lowers) <= 1e-12 and
                         max(positions) - min(positions) <= 1e-10)
    if not all(invariant):
        raise AssertionError("Expected dyadic-scale invariance failed.")

    report = [
        "# اختبار القدرة التنبؤية لمتغيرات الصندوق الثنائي",
        "",
        "## السؤال",
        "- هل تضيف إحداثيات الصندوق قدرة على التنبؤ بعمر نصف النظير، خارج مجرد وصف موضع الكتلة؟",
        "",
        "## العينة",
        f"- النظائر المستخدمة: {len(data):,}.",
        f"- العناصر الممثلة: {data['Z'].nunique():,}.",
        "- الحالات: أرضية ومطابقة مع AME2020، بعلامة جودة clean، وعمر نصف رقمي محدد بوحدة مدعومة.",
        "- استُبعدت الحالات المستقرة، والقيم المفقودة، والقيم المقيدة/التقريبية التي لا تمثل عمراً نصفياً رقمياً دقيقاً.",
        "",
        "## طريقة الاختبار",
        "- الهدف: log10 لعمر النصف بالثواني من NUBASE2020.",
        "- خط الأساس: Z وN وA وحد عدم التناظر النووي والحد الكولومي ومؤشر pairing.",
        "- نموذج الكتلة الخام: خط الأساس + M وM² من كتلة AME2020 الذرية.",
        "- نموذج الصندوق: خط الأساس + مؤشر الصندوق وموقع نسبي مستقل داخل كل صندوق، مع اعتراض وميل لكل صندوق.",
        "- نموذج الصندوق المضاف: الكتلة الخام + إحداثيات الصندوق؛ يختبر هل تضيف حدود الصندوق شيئاً بعد معرفة M.",
        "- منع تسرب مخطط الخصائص: مستويات الصندوق تُستخرج من بيانات التدريب فقط؛ مستوى يظهر في الاختبار ولا يظهر في التدريب يُرمّز بكتلة خصائص صفرية ولا ينشئ عموداً جديداً.",
        "- ضوابط التقسيم: صناديق متساوية العرض وكمية، بعدد فئات يساوي عدد مستويات الصندوق الثنائي المشغولة في مجموعة التدريب لكل تقسيم.",
        "- التحقق: 30 تقسيمًا متكررًا، مع حجب 25% من العناصر بالكامل في كل تقسيم؛ لا تظهر نظائر العنصر المحجوب في التدريب.",
        "- الانحدار ridge مع توحيد الخصائص من بيانات التدريب فقط؛ المقياس الأقل أفضل.",
        "",
        "## النتائج المجمعة",
        "| النموذج | وسيط MAE | متوسط MAE | وسيط R² |",
        "|---|---:|---:|---:|",
    ]
    for r in summary.itertuples():
        report.append(f"| {r.Model} | {r.Median_MAE_log10_s:.6f} | {r.Mean_MAE_log10_s:.6f} | {r.Median_R2:.5f} |")
    report += [
        "",
        "## المقارنات الزوجية",
        "| النموذج | تحسن مقابل الأساس | تحسن مقابل الكتلة الخام |",
        "|---|---:|---:|",
    ]
    for r in gains.itertuples():
        report.append(
            f"| {r.Model} | {r.Improved_vs_baseline_splits}/{N_SPLITS} | "
            f"{r.Improved_vs_raw_mass_splits}/{N_SPLITS} |"
        )
    report += [
        "",
        "## خاصية المقياس الثنائي",
        "- حدود الصندوق L=b×2^n وموقعه النسبي لا يتغيران عند استبدال b بـ 2^k×b مع إزاحة n بمقدار k.",
        "- لذلك لا يمكن تمييز 0.016 عن 0.008 أو 0.032 أو 0.004 أو 0.064 من مواضع الصندوق وحدها؛ يلزم مرساة مستقلة لتحديد أصل n.",
        "",
        "## حدود الاستنتاج",
        "- تحسن تمثيل الصندوق لا يثبت وحده آلية فيزيائية؛ فقد ينتج عن مرونة التقسيم القطعي.",
        "- مقارنة الصندوق بضوابط equal-width وquantile تختبر هل التفوق خاص بالحدود الثنائية أم أن أي تقسيم قطعي مشابه يحقق النتيجة.",
        "- عمر النصف متغير مستقل عن عملية حساب موضع الصندوق، لكنه يتأثر بعوامل نووية كثيرة غير موجودة كلها في هذا الاختبار.",
        "- نتائج التقسيمات المتكررة متداخلة؛ لا تُعامل كعينات مستقلة لحساب دلالة إحصائية.",
        "",
        "## الملفات",
        "- predictive_box_holdout_per_split.csv",
        "- predictive_box_holdout_summary.csv",
        "- predictive_box_holdout_paired_gains.csv",
        "- report_ar_predictive_box_holdout.md",
    ]
    (OUT / "report_ar_predictive_box_holdout.md").write_text("\n".join(report) + "\n", encoding="utf-8")
    print("\n".join(report))
    print("PREDICTIVE BOX HOLDOUT TEST COMPLETED")


if __name__ == "__main__":
    main()
