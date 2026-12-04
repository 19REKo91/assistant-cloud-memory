#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Control test: Coulomb and symmetry-energy contributions to matched pair increments.

Uses matched (Z,N) starts from the cumulative mass-defect analysis.
This is a liquid-drop/SEMF control, not a microscopic nuclear model.
"""
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "outputs"
SOURCE = OUT / "mass_defect_matched_pair_comparisons.csv"
MEV_PER_U = 931.49410242
A_C = 0.711       # MeV, conventional SEMF Coulomb coefficient
A_A = 23.7        # MeV, conventional SEMF symmetry coefficient
SEED = 160016


def stats(values):
    x = np.asarray(values, dtype=float)
    x = x[np.isfinite(x)]
    if not len(x):
        return {"n": 0, "mean": np.nan, "median": np.nan,
                "mae": np.nan, "rmse": np.nan}
    return {
        "n": int(len(x)),
        "mean": float(np.mean(x)),
        "median": float(np.median(x)),
        "mae": float(np.mean(np.abs(x))),
        "rmse": float(np.sqrt(np.mean(x ** 2))),
    }


def metrics(y, pred):
    residual = np.asarray(y, float) - np.asarray(pred, float)
    return stats(residual)


def fit_ols(x, y):
    """OLS with intercept; predictors are Coulomb and symmetry increments."""
    design = np.column_stack([np.ones(len(y)), np.asarray(x, float)])
    beta, *_ = np.linalg.lstsq(design, np.asarray(y, float), rcond=None)
    return beta


def main():
    if not SOURCE.exists():
        raise FileNotFoundError(f"Missing matched comparison file: {SOURCE}")
    df = pd.read_csv(SOURCE)
    required = ["Z_from", "N_from", "nn", "pn", "pp"]
    missing = [c for c in required if c not in df.columns]
    if missing:
        raise ValueError(f"Missing columns: {missing}")

    rows = []
    for r in df.itertuples(index=False):
        z = int(r.Z_from)
        n = int(r.N_from)
        a_final = z + n + 2
        # Same A_final for nn, pn and pp endpoints from a common start.
        def coulomb(z_final):
            return A_C * z_final * (z_final - 1) / (a_final ** (1 / 3))

        def symmetry(z_final):
            return A_A * (a_final - 2 * z_final) ** 2 / a_final

        c0 = coulomb(z)
        s0 = symmetry(z)
        for pair_type, dz, observed_u in (
            ("pn_minus_nn", 1, float(r.pn_minus_nn_u)),
            ("pp_minus_nn", 2, float(r.pp_minus_nn_u)),
        ):
            zf = z + dz
            # Binding energy contains -E_C - E_sym. The starting-nucleus
            # terms cancel when comparing pair additions from the same start.
            x_c = -(coulomb(zf) - c0)
            x_s = -(symmetry(zf) - s0)
            observed_mev = observed_u * MEV_PER_U
            rows.append({
                "Z_from": z, "N_from": n, "A_final": a_final,
                "comparison": pair_type,
                "observed_difference_MeV": observed_mev,
                "Coulomb_contribution_MeV": x_c,
                "Symmetry_contribution_MeV": x_s,
                "SEMF_fixed_prediction_MeV": x_c + x_s,
                "residual_fixed_SEMF_MeV": observed_mev - x_c - x_s,
            })

    out = pd.DataFrame(rows)
    if len(out) != 2 * len(df):
        raise AssertionError("Expected two matched comparisons per starting nucleus.")
    out.to_csv(OUT / "mass_defect_coulomb_symmetry_decomposition.csv",
               index=False, encoding="utf-8-sig")

    y = out["observed_difference_MeV"].to_numpy(float)
    xc = out["Coulomb_contribution_MeV"].to_numpy(float)
    xs = out["Symmetry_contribution_MeV"].to_numpy(float)
    x = np.column_stack([xc, xs])
    fixed = xc + xs

    # Split by starting nucleus, not by row, to prevent the two comparisons
    # from one nucleus leaking across train and test.
    starts = df[["Z_from", "N_from"]].drop_duplicates().to_numpy()
    rng = np.random.default_rng(SEED)
    order = rng.permutation(len(starts))
    n_train = int(round(0.8 * len(starts)))
    train_starts = {tuple(v) for v in starts[order[:n_train]]}
    train_mask = np.array([
        (int(z), int(n)) in train_starts
        for z, n in out[["Z_from", "N_from"]].to_numpy()
    ])
    test_mask = ~train_mask
    beta = fit_ols(x[train_mask], y[train_mask])
    fitted = beta[0] + x @ beta[1:]

    # Baselines and held-out metrics.
    train_mean = float(np.mean(y[train_mask]))
    holdout = {
        "n_test_rows": int(test_mask.sum()),
        "fixed_SEMF": metrics(y[test_mask], fixed[test_mask]),
        "fitted_SEMF": metrics(y[test_mask], fitted[test_mask]),
        "train_mean_baseline": metrics(
            y[test_mask], np.full(test_mask.sum(), train_mean)
        ),
    }

    all_metrics = {
        "fixed_SEMF": metrics(y, fixed),
        "fitted_SEMF_in_sample": metrics(y, fitted),
        "coulomb_only_fixed": metrics(y, xc),
        "symmetry_only_fixed": metrics(y, xs),
    }
    by_type = {}
    for name, group in out.groupby("comparison"):
        gy = group["observed_difference_MeV"].to_numpy(float)
        gc = group["Coulomb_contribution_MeV"].to_numpy(float)
        gs = group["Symmetry_contribution_MeV"].to_numpy(float)
        gp = group["SEMF_fixed_prediction_MeV"].to_numpy(float)
        gr = group["residual_fixed_SEMF_MeV"].to_numpy(float)
        by_type[name] = {
            "n": int(len(group)),
            "observed": stats(gy),
            "coulomb": stats(gc),
            "symmetry": stats(gs),
            "fixed_prediction": stats(gp),
            "fixed_residual": stats(gr),
        }

    # The two predictors are correlated; report that rather than hide it.
    predictor_corr = float(np.corrcoef(xc, xs)[0, 1])
    lines = [
        "# فصل مساهمتي كولوم وعدم التماثل في فروق إضافات النوكليونين",
        "",
        "## سؤال الاختبار",
        "هل يفسر التنافر الكولومي وحده انخفاض فرق pp−nn، أم يجب إدخال طاقة عدم التماثل البروتوني-النيوتروني أيضاً؟",
        "",
        "## طريقة الحساب",
        f"- النوى الابتدائية المشتركة: {len(df):,}. لكل نواة مقارنتان: pp−nn وpn−nn؛ المجموع {len(out):,}.",
        f"- حد كولوم: E_C = a_c Z(Z−1)/A^(1/3)، مع a_c={A_C:.3f} MeV.",
        f"- حد عدم التماثل: E_sym = a_a (A−2Z)^2/A، مع a_a={A_A:.1f} MeV.",
        "- في صيغة طاقة الربط، يظهر الحدان بإشارة سالبة؛ لذلك حُسب تغير مساهمتهما عند الانتقال من نقطة البداية إلى كل نواة نهائية.",
        "- المقارنة بين pp أو pn وبين nn من نقطة البداية نفسها تلغي مساهمة النواة الابتدائية، وتبقي فرق مساهمتي النهايتين.",
        "- هذه صيغة قطرة سائلة شبه تجريبية مبسطة؛ لا تتضمن القشور أو تفاصيل الاقتران أو التصحيحات المجهرية.",
        "",
        "## النتيجة باستخدام المعاملات القياسية دون ملاءمة",
        "| المقارنة | المرصود: الوسيط (MeV) | كولوم: الوسيط | عدم التماثل: الوسيط | مجموع SEMF: الوسيط | MAE للباقي (MeV) |",
        "|---|---:|---:|---:|---:|---:|",
    ]
    for name in ("pp_minus_nn", "pn_minus_nn"):
        v = by_type[name]
        lines.append(
            f"| {name} | {v['observed']['median']:.3f} | "
            f"{v['coulomb']['median']:.3f} | {v['symmetry']['median']:.3f} | "
            f"{v['fixed_prediction']['median']:.3f} | {v['fixed_residual']['mae']:.3f} |"
        )
    lines += [
        "",
        "## جودة التفسير على كل المقارنات",
        f"- ارتباط متغيري كولوم وعدم التماثل: {predictor_corr:.4f}.",
        f"- MAE للباقي عند جمع الحدين القياسيين: {all_metrics['fixed_SEMF']['mae']:.3f} MeV.",
        f"- RMSE للباقي عند جمع الحدين القياسيين: {all_metrics['fixed_SEMF']['rmse']:.3f} MeV.",
        f"- MAE عند كولوم وحده: {all_metrics['coulomb_only_fixed']['mae']:.3f} MeV.",
        f"- MAE عند عدم التماثل وحده: {all_metrics['symmetry_only_fixed']['mae']:.3f} MeV.",
        "",
        "## ملاءمة معاملات على التدريب ثم اختبار محجوز",
        f"- قُسمت النوى الابتدائية إلى تدريب واختبار بنسبة 80/20، مع إبقاء المقارنتين الخاصتين بكل نواة في القسم نفسه.",
        f"- عدد صفوف الاختبار: {holdout['n_test_rows']:,}.",
        f"- المعاملات الملائمة من التدريب: الثابت={beta[0]:.4f} MeV، معامل كولوم={beta[1]:.4f}، معامل عدم التماثل={beta[2]:.4f}.",
        f"- MAE في الاختبار المحجوز، SEMF بالمعاملات القياسية: {holdout['fixed_SEMF']['mae']:.3f} MeV.",
        f"- MAE في الاختبار المحجوز، المعاملات الملائمة من التدريب: {holdout['fitted_SEMF']['mae']:.3f} MeV.",
        f"- MAE لخط أساس متوسط التدريب: {holdout['train_mean_baseline']['mae']:.3f} MeV.",
        f"- RMSE في الاختبار المحجوز، SEMF القياسي: {holdout['fixed_SEMF']['rmse']:.3f} MeV.",
        f"- RMSE في الاختبار المحجوز، النموذج الملائم: {holdout['fitted_SEMF']['rmse']:.3f} MeV.",
        "",
        "## التفسير والحدود",
        "- لا يفسر حد كولوم وحده هذه الفروق: مساهمة عدم التماثل كبيرة ومعاكسة له في المقارنات نفسها.",
        "- تقارب مجموع الحدين من البيانات يدعم أن فرق pp وnn ليس أثراً كولومياً صافياً؛ إنه محصلة حدين كبيرين على الأقل.",
        "- الملاءمة الإحصائية لا تثبت أن معاملات النموذج تمثل مساهمات فيزيائية معزولة؛ فقد تمتص آثار القشور والاقتران والبنية المجهرية.",
        "- اختبار الحجز حسب نواة البداية يقلل تسرب المقارنتين المزدوجتين، لكنه ليس تحققاً خارجياً مستقلاً عن AME2020.",
        "- لا يُستنتج من هذا التحليل أن 0.016u ثابت أو منشأ للقوة النووية. هذا اختبار تفسير للفروق بين أنواع الإضافة فقط.",
        "",
        "## الملفات",
        "- mass_defect_coulomb_symmetry_decomposition.csv",
        "- mass_defect_coulomb_symmetry_report_ar.md",
    ]
    z_section = [
        "",
        "## دقة النموذج بحسب مجال العدد الذري Z",
        "| المجال | المقارنات | MAE للباقي (MeV) | RMSE (MeV) |",
        "|---|---:|---:|---:|",
    ]
    for label, mask in (
        ("Z<10", out["Z_from"] < 10),
        ("10<=Z<30", (out["Z_from"] >= 10) & (out["Z_from"] < 30)),
        ("30<=Z<60", (out["Z_from"] >= 30) & (out["Z_from"] < 60)),
        ("Z>=60", out["Z_from"] >= 60),
    ):
        z_stats = stats(out.loc[mask, "residual_fixed_SEMF_MeV"].to_numpy(float))
        z_section.append(
            f"| {label} | {z_stats['n']:,} | {z_stats['mae']:.3f} | "
            f"{z_stats['rmse']:.3f} |"
        )
    insert_at = lines.index("## التفسير والحدود")
    lines[insert_at:insert_at] = z_section

    (OUT / "mass_defect_coulomb_symmetry_report_ar.md").write_text(
        "\n".join(lines) + "\n", encoding="utf-8"
    )
    print("\n".join(lines))
    print("COULOMB-SYMMETRY DECOMPOSITION TEST COMPLETED")


if __name__ == "__main__":
    main()
