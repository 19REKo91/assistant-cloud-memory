#!/usr/bin/env python3
"""Isobar-controlled test of 0.008u / 0.016u brick phase against AME2020 data.

Run from repository root:
  python PROJECTS/nuclear-isotope-audit/scripts/isobar_brick_residual_test.py

Reads the existing clean cumulative CSV. Does not modify source data.
"""
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[3]
INPUT = ROOT / "PROJECTS/nuclear-isotope-audit/outputs/isotope_cumulative_steps_clean.csv"
OUT = ROOT / "PROJECTS/nuclear-isotope-audit/outputs/isobar_brick_residual_test.csv"
REPORT = ROOT / "PROJECTS/nuclear-isotope-audit/reports/isobar_brick_residual_test.md"
MAGIC = np.array([2, 8, 20, 28, 50, 82, 126], dtype=float)

df = pd.read_csv(INPUT)
required = ["A", "Z", "N", "Symbol", "Quality_class", "Ground_state_candidate",
            "AME_match", "AME_estimated_or_flagged", "AME_atomic_mass_u",
            "AME_mass_defect_u_from_binding"]
missing = [c for c in required if c not in df.columns]
if missing:
    raise SystemExit(f"Missing columns: {missing}")

# Clean ground-state AME rows only; exclude estimated/flagged masses.
for c in ["A", "Z", "N", "AME_atomic_mass_u", "AME_mass_defect_u_from_binding"]:
    df[c] = pd.to_numeric(df[c], errors="coerce")
clean = df[
    (df.Quality_class == "clean")
    & (df.Ground_state_candidate.astype(str).str.lower() == "true")
    & (df.AME_match.astype(str).str.lower() == "true")
    & (df.AME_estimated_or_flagged.astype(str).str.lower() == "false")
].dropna(subset=["A", "Z", "N", "AME_atomic_mass_u",
                "AME_mass_defect_u_from_binding"]).copy()

# Same-A (isobar) groups: remove each A group's mean before testing phase.
clean["D"] = clean["AME_mass_defect_u_from_binding"]
clean["D_centered_A"] = clean["D"] - clean.groupby("A")["D"].transform("mean")

# Also remove a simple within-A linear Z trend, leaving local isobar residuals.
def detrend(g):
    if len(g) < 3 or g.Z.nunique() < 3:
        g = g.copy()
        g["R_isobar"] = np.nan
        return g
    x = g.Z.to_numpy(dtype=float)
    y = g.D.to_numpy(dtype=float)
    slope, intercept = np.polyfit(x, y, 1)
    g = g.copy()
    g["R_isobar"] = y - (intercept + slope * x)
    return g

clean = clean.groupby("A", group_keys=False).apply(detrend, include_groups=True)

# Test whether residuals align unusually closely with either grid.
# Distance-to-grid is compared with a uniform-phase expectation b/4.
valid = clean.dropna(subset=["R_isobar"]).copy()
results = []
for b in (0.008, 0.016):
    phase = np.mod(valid.R_isobar.to_numpy(), b)
    distance = np.minimum(phase, b - phase)
    results.append({
        "brick_u": b,
        "n_isobars": len(valid),
        "mean_abs_distance_u": float(distance.mean()),
        "uniform_phase_reference_u": b / 4,
        "ratio_to_uniform": float(distance.mean() / (b / 4)),
        "within_10pct_step": float((distance <= 0.1 * b).mean()),
        "uniform_expected_within_10pct": 0.2,
    })

out = valid[["A", "Z", "N", "Symbol", "D", "D_centered_A", "R_isobar"]].copy()
for b in (0.008, 0.016):
    phase = np.mod(out.R_isobar.to_numpy(), b)
    out[f"distance_to_{b:.3f}u_grid"] = np.minimum(phase, b - phase)
out.to_csv(OUT, index=False)

summary = pd.DataFrame(results)
REPORT.parent.mkdir(parents=True, exist_ok=True)
lines = [
    "# اختبار اصطفاف بواقي النظائر المتساوية A مع شبكة الطوبة",
    "",
    f"- المصدر: `{INPUT.relative_to(ROOT)}` (AME2020/NUBASE2020).",
    f"- السجلات النظيفة بعد التصفية: {len(clean)}.",
    f"- السجلات الداخلة في إزالة اتجاه Z داخل مجموعات A (مجموعات فيها 3 نقاط على الأقل): {len(valid)}.",
    "- عُرّف الباقي داخل كل A بعد طرح خط اتجاه خطي مع Z؛ هذا ضبط وصفي لا نموذج نووي كامل.",
    "",
    "| الشبكة | متوسط البعد (u) | مرجع الطور المنتظم (u) | النسبة إلى المرجع | ضمن 10% من الخطوة | المتوقع عشوائياً |",
    "|---:|---:|---:|---:|---:|---:|",
]
for r in results:
    lines.append(f"| {r['brick_u']:.3f}u | {r['mean_abs_distance_u']:.8f} | {r['uniform_phase_reference_u']:.8f} | {r['ratio_to_uniform']:.3f} | {100*r['within_10pct_step']:.2f}% | 20% |")
lines += [
    "",
    "## تفسير الاختبار",
    "",
    "القيمة الأقل من 1 في النسبة إلى مرجع الطور المنتظم تعني اصطفافاً أقرب من هذا المرجع الوصفي؛ والقيمة الأعلى من 1 تعني اصطفافاً أضعف. لا تكفي هذه المقارنة وحدها لإثبات دلالة إحصائية؛ يلزم اختبار تبديل يحافظ على مجموعات A وتوزيع البواقي.",
    "",
    "هذا الاختبار لا يغيّر تعريف الطوبة، ولا يثبت وجود وحدات كتلية منفصلة. كما أن إزالة اتجاه خطي داخل A لا تزيل بالضرورة كل آثار pairing أو shell؛ تُستخدم النتيجة كفحص أولي مضبوط جزئياً.",
    "",
    "لم تُعدّل بيانات المصدر. شغّل السكربت محلياً لإنتاج CSV والتقرير.",
]
REPORT.write_text("\n".join(lines) + "\n", encoding="utf-8")
print(summary.to_string(index=False))
print(f"Saved: {OUT}")
print(f"Saved: {REPORT}")
