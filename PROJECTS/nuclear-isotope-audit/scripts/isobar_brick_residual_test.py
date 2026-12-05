#!/usr/bin/env python3
"""Isobar-controlled residual test for the user's 0.016u brick (0.008u half-brick).

Run from repository root:
  python PROJECTS/nuclear-isotope-audit/scripts/isobar_brick_residual_test.py

Reads the existing AME2020/NUBASE2020-derived clean CSV only. It never edits source data.
Outputs a CSV, a PNG figure, and a Markdown report.
Dependencies: numpy, pandas, matplotlib.
"""
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[3]
BASE = ROOT / "PROJECTS/nuclear-isotope-audit"
INPUT = BASE / "outputs/isotope_cumulative_steps_clean.csv"
OUT = BASE / "outputs/isobar_brick_residual_test.csv"
SUMMARY = BASE / "outputs/isobar_brick_residual_test_summary.csv"
FIGURE = BASE / "outputs/isobar_brick_residual_test.png"
REPORT = BASE / "reports/isobar_brick_residual_test.md"
GRIDS = (0.008, 0.016)

def as_bool(series):
    return series.astype(str).str.strip().str.lower().isin({"true", "1", "yes", "y"})

def main():
    if not INPUT.exists():
        raise SystemExit(f"Input file not found: {INPUT}")
    df = pd.read_csv(INPUT, encoding="utf-8-sig")
    required = ["A", "Z", "N", "Symbol", "Quality_class",
                "Ground_state_candidate", "AME_match",
                "AME_estimated_or_flagged", "AME_mass_defect_u_from_binding"]
    missing = [c for c in required if c not in df.columns]
    if missing:
        raise SystemExit("Missing required columns: " + ", ".join(missing))

    for c in ["A", "Z", "N", "AME_mass_defect_u_from_binding"]:
        df[c] = pd.to_numeric(df[c], errors="coerce")
    clean = df[
        df["Quality_class"].astype(str).str.strip().str.lower().eq("clean")
        & as_bool(df["Ground_state_candidate"])
        & as_bool(df["AME_match"])
        & ~as_bool(df["AME_estimated_or_flagged"])
    ].dropna(subset=["A", "Z", "N", "AME_mass_defect_u_from_binding"]).copy()

    clean["D"] = clean["AME_mass_defect_u_from_binding"]
    clean["D_centered_A"] = clean["D"] - clean.groupby("A")["D"].transform("mean")

    # Remove a linear Z trend independently within each isobaric A group.
    # Groups with fewer than 3 distinct Z values cannot support this fit.
    records = []
    for A, g in clean.groupby("A", sort=True):
        if len(g) < 3 or g["Z"].nunique() < 3:
            continue
        x = g["Z"].to_numpy(dtype=float)
        y = g["D"].to_numpy(dtype=float)
        slope, intercept = np.polyfit(x, y, 1)
        r = g.copy()
        r["isobar_slope_u_per_Z"] = slope
        r["isobar_intercept_u"] = intercept
        r["R_isobar"] = y - (intercept + slope * x)
        records.append(r)
    if not records:
        raise SystemExit("No isobar groups with at least 3 distinct Z values.")
    valid = pd.concat(records, ignore_index=True)

    results = []
    for b in GRIDS:
        phase = np.mod(valid["R_isobar"].to_numpy(), b)
        distance = np.minimum(phase, b - phase)
        results.append({
            "grid_u": b,
            "n_residuals": len(valid),
            "n_isobars": valid["A"].nunique(),
            "mean_distance_u": float(distance.mean()),
            "median_distance_u": float(np.median(distance)),
            "uniform_phase_reference_u": b / 4.0,
            "ratio_to_uniform": float(distance.mean() / (b / 4.0)),
            "within_10pct_grid_step": float(np.mean(distance <= 0.1 * b)),
            "uniform_expected_within_10pct": 0.20,
        })
        valid[f"distance_to_{b:.3f}u_grid"] = distance

    keep = ["A", "Z", "N", "Symbol", "D", "D_centered_A",
            "isobar_slope_u_per_Z", "R_isobar"] + [
            f"distance_to_{b:.3f}u_grid" for b in GRIDS]
    valid[keep].to_csv(OUT, index=False)
    summary = pd.DataFrame(results)
    summary.to_csv(SUMMARY, index=False)

    # Plot actual residual distribution and phase-distance comparison.
    fig, axes = plt.subplots(1, 2, figsize=(13, 5.2))
    axes[0].hist(valid["R_isobar"], bins=45, edgecolor="black", linewidth=0.35)
    axes[0].axvline(0, linestyle="--", linewidth=1)
    axes[0].set_title("Within-isobar residuals after linear Z detrending")
    axes[0].set_xlabel("Residual mass defect (u)")
    axes[0].set_ylabel("Number of nuclides")
    axes[0].grid(alpha=0.2)

    labels = [f'{r["grid_u"]:.3f}u' for r in results]
    observed = [r["mean_distance_u"] for r in results]
    expected = [r["uniform_phase_reference_u"] for r in results]
    x = np.arange(len(labels))
    width = 0.36
    axes[1].bar(x - width/2, observed, width, label="Observed mean distance")
    axes[1].bar(x + width/2, expected, width, label="Uniform-phase reference")
    axes[1].set_xticks(x, labels)
    axes[1].set_ylabel("Mean distance to nearest grid point (u)")
    axes[1].set_title("Grid alignment vs uniform phase")
    axes[1].legend()
    axes[1].grid(axis="y", alpha=0.2)
    fig.suptitle("Isobar-controlled brick-grid residual test", fontsize=14)
    fig.tight_layout()
    FIGURE.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(FIGURE, dpi=180, bbox_inches="tight")
    plt.close(fig)

    lines = [
        "# اختبار اصطفاف بواقي النظائر المتساوية A مع شبكة الطوبة",
        "",
        f"- ملف المصدر: `{INPUT.relative_to(ROOT)}`.",
        "- المصدر العلمي الموروث للبيانات: AME2020/NUBASE2020؛ لم تُعدّل بيانات المصدر.",
        f"- السجلات بعد شروط clean والحالة الأرضية المرشحة ومطابقة AME واستبعاد المقدّر/المعلّم: {len(clean)}.",
        f"- السجلات المستخدمة بعد اشتراط 3 قيم Z متميزة على الأقل داخل A وإزالة اتجاه Z الخطي: {len(valid)}.",
        f"- مجموعات A المستخدمة: {valid['A'].nunique()}.",
        "- الباقي هو عيب الكتلة المشتق من طاقة الربط بعد إزالة خط اتجاه خطي مع Z داخل كل مجموعة A؛ إنه فحص وصفي مضبوط جزئياً، وليس نموذجاً نووياً كاملاً.",
        "",
        "| الشبكة | عدد البواقي | متوسط البعد (u) | وسيط البعد (u) | مرجع الطور المنتظم (u) | النسبة إلى المرجع | ضمن 10% من الخطوة |",
        "|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for r in results:
        lines.append(
            f'| {r["grid_u"]:.3f}u | {r["n_residuals"]} | {r["mean_distance_u"]:.8f} | '
            f'{r["median_distance_u"]:.8f} | {r["uniform_phase_reference_u"]:.8f} | '
            f'{r["ratio_to_uniform"]:.3f} | {100*r["within_10pct_grid_step"]:.2f}% |'
        )
    lines += [
        "",
        "## القراءة",
        "",
        "النسبة إلى مرجع الطور المنتظم أقل من 1 تعني أن متوسط البعد عن الشبكة أصغر من توقع طور منتظم بسيط؛ وأكبر من 1 تعني اصطفافاً أضعف. هذا المرجع ليس اختبار دلالة إحصائية ولا يحافظ وحده على الترابطات النووية.",
        "",
        "شبكة 0.008u هي نصف الطوبة الأساسية 0.016u، وليستا تعريفين متنافسين. إزالة الاتجاه الخطي داخل A لا تزيل بالضرورة آثار الزوجية أو الأغلفة أو عدم اليقين. لذلك لا تُفسّر أي قرب عددي هنا على أنه إثبات لوحدة كتلية منفصلة.",
        "",
        "## الملفات الناتجة",
        "",
        f"- البيانات التفصيلية: `{OUT.relative_to(ROOT)}`",
        f"- ملخص المقارنة: `{SUMMARY.relative_to(ROOT)}`",
        f"- الرسم: `{FIGURE.relative_to(ROOT)}`",
        "",
        "## إعادة التشغيل",
        "",
        "```bash",
        "python -m pip install numpy pandas matplotlib",
        "python PROJECTS/nuclear-isotope-audit/scripts/isobar_brick_residual_test.py",
        "```",
        "",
        "لا يشغّل هذا السكربت GitHub Actions أو محرك المشروع، ولا يغيّر ملف البيانات المصدر.",
    ]
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(summary.to_string(index=False))
    print(f"Rows: clean={len(clean)}, detrended={len(valid)}, A-groups={valid['A'].nunique()}")
    print(f"Saved: {OUT}")
    print(f"Saved: {SUMMARY}")
    print(f"Saved: {FIGURE}")
    print(f"Saved: {REPORT}")

if __name__ == "__main__":
    main()
