#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""SEMF control: Coulomb, symmetry and pairing contributions.

Compares matched pp-nn and pn-nn binding-increment differences from identical
starting nuclei. This is a liquid-drop control, not a microscopic model.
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
A_P = 12.0        # MeV, conventional pairing coefficient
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


def residual_metrics(y, prediction):
    return stats(np.asarray(y, float) - np.asarray(prediction, float))


def pairing(z, n, a):
    """SEMF pairing term: + even-even, - odd-odd, zero for odd A."""
    if a % 2:
        return 0.0
    scale = A_P / (a ** 0.75)
    if z % 2 == 0 and n % 2 == 0:
        return scale
    if z % 2 == 1 and n % 2 == 1:
        return -scale
    return 0.0


def fit_ols(x, y):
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
        z, n = int(r.Z_from), int(r.N_from)
        a_final = z + n + 2

        def coulomb(zf):
            return A_C * zf * (zf - 1) / (a_final ** (1 / 3))

        def symmetry(zf):
            return A_A * (a_final - 2 * zf) ** 2 / a_final

        z_nn, n_nn = z, n + 2
        c_nn, s_nn = coulomb(z_nn), symmetry(z_nn)
        p_nn = pairing(z_nn, n_nn, a_final)

        for pair_type, dz, dn, observed_u in (
            ("pn_minus_nn", 1, 1, float(r.pn_minus_nn_u)),
            ("pp_minus_nn", 2, 0, float(r.pp_minus_nn_u)),
        ):
            zf, nf = z + dz, n + dn
            x_c = -(coulomb(zf) - c_nn)
            x_s = -(symmetry(zf) - s_nn)
            x_p = pairing(zf, nf, a_final) - p_nn
            observed_mev = observed_u * MEV_PER_U
            prediction_no_pair = x_c + x_s
            prediction_with_pair = prediction_no_pair + x_p
            rows.append({
                "Z_from": z, "N_from": n, "A_final": a_final,
                "comparison": pair_type,
                "observed_difference_MeV": observed_mev,
                "Coulomb_contribution_MeV": x_c,
                "Symmetry_contribution_MeV": x_s,
                "Pairing_contribution_MeV": x_p,
                "SEMF_no_pair_prediction_MeV": prediction_no_pair,
                "SEMF_with_pair_prediction_MeV": prediction_with_pair,
                "residual_no_pair_MeV": observed_mev - prediction_no_pair,
                "residual_with_pair_MeV": observed_mev - prediction_with_pair,
            })

    out = pd.DataFrame(rows)
    if len(out) != 2 * len(df):
        raise AssertionError("Expected two matched comparisons per starting nucleus.")
    out.to_csv(OUT / "mass_defect_coulomb_symmetry_decomposition.csv",
               index=False, encoding="utf-8-sig")

    y = out["observed_difference_MeV"].to_numpy(float)
    xc = out["Coulomb_contribution_MeV"].to_numpy(float)
    xs = out["Symmetry_contribution_MeV"].to_numpy(float)
    xp = out["Pairing_contribution_MeV"].to_numpy(float)
    x = np.column_stack([xc, xs, xp])
    fixed_no_pair = xc + xs
    fixed_with_pair = fixed_no_pair + xp

    # Split by starting nucleus, keeping both paired comparisons together.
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
    train_mean = float(np.mean(y[train_mask]))
    holdout = {
        "n_test_rows": int(test_mask.sum()),
        "fixed_no_pair": residual_metrics(y[test_mask], fixed_no_pair[test_mask]),
        "fixed_with_pair": residual_metrics(y[test_mask], fixed_with_pair[test_mask]),
        "fitted_with_pair": residual_metrics(y[test_mask], fitted[test_mask]),
        "train_mean_baseline": residual_metrics(
            y[test_mask], np.full(test_mask.sum(), train_mean)
        ),
    }

    all_metrics = {
        "fixed_no_pair": residual_metrics(y, fixed_no_pair),
        "fixed_with_pair": residual_metrics(y, fixed_with_pair),
        "fitted_with_pair_in_sample": residual_metrics(y, fitted),
        "coulomb_only": residual_metrics(y, xc),
        "symmetry_only": residual_metrics(y, xs),
    }
    by_type = {}
    for name, group in out.groupby("comparison"):
        by_type[name] = {
            "observed": stats(group["observed_difference_MeV"]),
            "coulomb": stats(group["Coulomb_contribution_MeV"]),
            "symmetry": stats(group["Symmetry_contribution_MeV"]),
            "pairing": stats(group["Pairing_contribution_MeV"]),
            "prediction": stats(group["SEMF_with_pair_prediction_MeV"]),
            "residual_no_pair": stats(group["residual_no_pair_MeV"]),
            "residual_with_pair": stats(group["residual_with_pair_MeV"]),
        }

    predictor_corr = float(np.corrcoef(xc, xs)[0, 1])
    lines = [
        "# فصل كولوم وعدم التماثل والاقتران في فروق إضافات النوكليونين",
        "",
        "## سؤال الاختبار",
        "بعد فصل كولوم وعدم التماثل، هل يحسّن حد الاقتران تفسير فرق pn−nn كما تتنبأ صيغة القطرة السائلة؟",
        "",
        "## طريقة الحساب",
        f"- النوى الابتدائية المشتركة: {len(df):,}. لكل نواة مقارنتان: pp−nn وpn−nn؛ المجموع {len(out):,}.",
        f"- حد كولوم: E_C = a_c Z(Z−1)/A^(1/3)، مع a_c={A_C:.3f} MeV.",
        f"- حد عدم التماثل: E_sym = a_a (A−2Z)^2/A، مع a_a={A_A:.1f} MeV.",
        f"- حد الاقتران: δ=+a_p/A^(3/4) للزوجي-الزوجي، و−a_p/A^(3/4) للفردي-الفردي، وصفر عند A الفردي؛ a_p={A_P:.1f} MeV.",
        "- حُسبت مساهمة كل حد كفرق بين النواة النهائية للمسار والنواة النهائية لمسار nn، من نقطة البداية نفسها.",
        "- وفق هذا التعريف، يتلاشى حد الاقتران في pp−nn لأن زوجية Z وN لا تتغير عند إضافة 2 من نوع واحد؛ وقد يظهر في pn−nn لأن زوجية Z وN تنقلب معاً.",
        "- هذه صيغة قطرة سائلة شبه تجريبية مبسطة؛ لا تتضمن القشور أو التفاصيل المجهرية.",
        "",
        "## النتائج بالمعاملات القياسية دون ملاءمة",
        "| المقارنة | وسيط المرصود | كولوم | عدم التماثل | متوسط القيمة المطلقة للاقتران | وسيط مجموع الحدود | MAE قبل الاقتران | MAE بعد الاقتران |",
        "|---|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for name in ("pp_minus_nn", "pn_minus_nn"):
        v = by_type[name]
        lines.append(
            f"| {name} | {v['observed']['median']:.3f} | "
            f"{v['coulomb']['median']:.3f} | {v['symmetry']['median']:.3f} | "
            f"{v['pairing']['mae']:.3f} | {v['prediction']['median']:.3f} | "
            f"{v['residual_no_pair']['mae']:.3f} | {v['residual_with_pair']['mae']:.3f} |"
        )
    lines += [
        "",
        "## جودة التفسير الإجمالية",
        f"- ارتباط متغيري كولوم وعدم التماثل: {predictor_corr:.4f}.",
        f"- MAE للباقي دون الاقتران: {all_metrics['fixed_no_pair']['mae']:.3f} MeV.",
        f"- MAE للباقي بعد إضافة الاقتران: {all_metrics['fixed_with_pair']['mae']:.3f} MeV.",
        f"- RMSE للباقي دون الاقتران: {all_metrics['fixed_no_pair']['rmse']:.3f} MeV.",
        f"- RMSE للباقي بعد إضافة الاقتران: {all_metrics['fixed_with_pair']['rmse']:.3f} MeV.",
        f"- MAE عند كولوم وحده: {all_metrics['coulomb_only']['mae']:.3f} MeV؛ وعند عدم التماثل وحده: {all_metrics['symmetry_only']['mae']:.3f} MeV.",
        "",
        "## اختبار محجوز حسب نواة البداية",
        f"- تقسيم 80/20 للنوى الابتدائية؛ بقيت مقارنتا كل نواة في القسم نفسه. صفوف الاختبار: {holdout['n_test_rows']:,}.",
        f"- معاملات التدريب: الثابت={beta[0]:.4f} MeV، كولوم={beta[1]:.4f}، عدم التماثل={beta[2]:.4f}، الاقتران={beta[3]:.4f}.",
        f"- MAE الاختبار: SEMF بلا اقتران={holdout['fixed_no_pair']['mae']:.3f} MeV؛ مع الاقتران القياسي={holdout['fixed_with_pair']['mae']:.3f} MeV؛ معاملات ملائمة من التدريب={holdout['fitted_with_pair']['mae']:.3f} MeV؛ متوسط التدريب={holdout['train_mean_baseline']['mae']:.3f} MeV.",
        f"- RMSE الاختبار: بلا اقتران={holdout['fixed_no_pair']['rmse']:.3f} MeV؛ مع الاقتران={holdout['fixed_with_pair']['rmse']:.3f} MeV؛ معاملات ملائمة={holdout['fitted_with_pair']['rmse']:.3f} MeV.",
        "",
        "## دقة النموذج بحسب العدد الذري Z",
        "| المجال | المقارنات | MAE بعد الاقتران (MeV) | RMSE (MeV) |",
        "|---|---:|---:|---:|",
    ]
    for label, mask in (
        ("Z<10", out["Z_from"] < 10),
        ("10<=Z<30", (out["Z_from"] >= 10) & (out["Z_from"] < 30)),
        ("30<=Z<60", (out["Z_from"] >= 30) & (out["Z_from"] < 60)),
        ("Z>=60", out["Z_from"] >= 60),
    ):
        z_stats = stats(out.loc[mask, "residual_with_pair_MeV"])
        lines.append(
            f"| {label} | {z_stats['n']:,} | {z_stats['mae']:.3f} | "
            f"{z_stats['rmse']:.3f} |"
        )
    magic_numbers = (2, 8, 20, 28, 50, 82, 126)
    def crosses_magic(start, end):
        return any(min(start, end) < m <= max(start, end)
                   for m in magic_numbers)
    shell_rows = []
    for row in out.itertuples(index=False):
        z, n = int(row.Z_from), int(row.N_from)
        if row.comparison == "pp_minus_nn":
            alt_z, alt_n = z + 2, n
        else:
            alt_z, alt_n = z + 1, n + 1
        nn_z, nn_n = z, n + 2
        crossing = (
            crosses_magic(z, alt_z) or crosses_magic(n, alt_n)
            or crosses_magic(z, nn_z) or crosses_magic(n, nn_n)
        )
        nearest = min(
            abs(v - m)
            for v in (alt_z, alt_n, nn_z, nn_n)
            for m in magic_numbers
        )
        shell_rows.append({
            "comparison": row.comparison,
            "crossing": crossing,
            "near_closure": nearest <= 1,
            "residual": float(row.residual_with_pair_MeV),
        })
    shell_df = pd.DataFrame(shell_rows)
    lines += [
        "",
        "## فحص أثر عبور أعداد سحرية أو الاقتراب منها",
        "- الأعداد السحرية المستخدمة: 2، 8، 20، 28، 50، 82، 126 للبروتونات والنيوترونات.",
        "- عُدّ المسار عابراً إذا قطع أحد مساري الإضافة (المقارن والمرجعي nn) عدداً سحرياً؛ وعُدّ قريباً إذا انتهت إحدى النواتين النهائيتين على مسافة لا تتجاوز وحدة واحدة من عدد سحري.",
        "| المجموعة | المقارنات | MAE للباقي (MeV) | RMSE (MeV) |",
        "|---|---:|---:|---:|",
    ]
    for label, mask in (
        ("يعبر عدداً سحرياً", shell_df["crossing"]),
        ("لا يعبر عدداً سحرياً", ~shell_df["crossing"]),
        ("نهاية قريبة من عدد سحري", shell_df["near_closure"]),
        ("بعيد عن إغلاق سحري", ~shell_df["near_closure"]),
    ):
        shell_stats = stats(shell_df.loc[mask, "residual"])
        lines.append(
            f"| {label} | {shell_stats['n']:,} | {shell_stats['mae']:.3f} | "
            f"{shell_stats['rmse']:.3f} |"
        )
    for pair_name, pair_label in (
        ("pp_minus_nn", "pp−nn"),
        ("pn_minus_nn", "pn−nn"),
    ):
        group = shell_df[shell_df["comparison"] == pair_name]
        for crossing_value, label in (
            (True, f"{pair_label}: يعبر"),
            (False, f"{pair_label}: لا يعبر"),
        ):
            shell_stats = stats(group.loc[group["crossing"] == crossing_value, "residual"])
            lines.append(
                f"| {label} | {shell_stats['n']:,} | {shell_stats['mae']:.3f} | "
                f"{shell_stats['rmse']:.3f} |"
            )
    lines += [
        "",
        "## التفسير والحدود",
        "- حد كولوم وحده لا يفسر الفروق؛ حد عدم التماثل كبير ومعاكس له.",
        "- حد الاقتران له بنية انتقائية: لا يضيف فرقاً في pp−nn ضمن صيغة SEMF، لكنه يغيّر pn−nn بحسب زوجية النواة الابتدائية.",
        "- إذا انخفض الخطأ بعد إدخال الاقتران، فهذا توافق مع بنية الصيغة لا إثبات أن معاملات الحدود تمثل مساهمات معزولة في الطبيعة.",
        "- بقيت بواقي النموذج أكبر عند عبور الأعداد السحرية أو قرب الإغلاق السحري في هذا التقسيم الوصفي؛ وهذا يتفق مع أن نموذج القطرة السائلة لا يلتقط طاقات القشرة. لكنه ليس اختباراً سببياً، والتصنيف يعتمد قائمة الأعداد السحرية المختارة.",
        "- اختبار الحجز يقلل تسرب المقارنتين المزدوجتين، لكنه ليس تحققاً خارجياً مستقلاً عن AME2020.",
        "- لا يثبت هذا التحليل أن 0.016u ثابت أو منشأ للقوة النووية؛ إنه يفحص تفسير الفروق بين مسارات إضافة النوكليونات.",
        "",
        "## الملفات",
        "- mass_defect_coulomb_symmetry_decomposition.csv",
        "- mass_defect_coulomb_symmetry_report_ar.md",
    ]
    (OUT / "mass_defect_coulomb_symmetry_report_ar.md").write_text(
        "\n".join(lines) + "\n", encoding="utf-8"
    )
    print("\n".join(lines))
    print("COULOMB-SYMMETRY-PAIRING DECOMPOSITION TEST COMPLETED")


if __name__ == "__main__":
    main()
