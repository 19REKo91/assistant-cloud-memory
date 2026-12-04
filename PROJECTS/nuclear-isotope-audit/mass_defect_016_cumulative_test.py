#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Cumulative nuclear mass-defect test for the candidate 0.016 u scale.

0.016 u is NOT treated as a brick, a box width, or a mass-grid unit.
For fixed Z, D(Z,N+2)-D(Z,N) is tested as the cumulative change in
binding-derived mass defect across two added neutrons (S_2n/c^2).
A second calculation from AME atomic masses independently checks S_2n.
"""
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "outputs"
SOURCE = OUT / "isotope_cumulative_steps_clean.csv"
MEV_PER_U = 931.49410242
NEUTRON_MASS_U = 1.00866491595
CANDIDATES = (0.008, 0.012, 0.016)
MAGIC_N = (2, 8, 20, 28, 50, 82, 126, 184)


def stats(values):
    x = np.asarray(values, dtype=float)
    x = x[np.isfinite(x)]
    if not len(x):
        return {"n": 0}
    q = lambda p: float(np.quantile(x, p, method="lower"))
    out = {
        "n": int(len(x)),
        "mean_u": float(np.mean(x)),
        "median_u": float(np.median(x)),
        "q10_u": q(0.10),
        "q25_u": q(0.25),
        "q75_u": q(0.75),
        "q90_u": q(0.90),
        "min_u": float(np.min(x)),
        "max_u": float(np.max(x)),
    }
    for candidate in CANDIDATES:
        key = f"{candidate:.3f}"
        out[f"mae_to_{key}_u"] = float(np.mean(np.abs(x - candidate)))
        out[f"within_0p001_of_{key}"] = int(np.sum(np.abs(x - candidate) <= 0.001))
    return out


def format_stats(label, result):
    if not result.get("n"):
        return f"- {label}: لا توجد مقارنات."
    return (
        f"- {label}: n={result['n']:,}، المتوسط={result['mean_u']:.8f}u، "
        f"الوسيط={result['median_u']:.8f}u، "
        f"MAE إلى 0.016u={result['mae_to_0.016_u']:.8f}u."
    )


def main():
    if not SOURCE.exists():
        raise FileNotFoundError(f"Run main.py first; missing {SOURCE}")
    df = pd.read_csv(SOURCE, low_memory=False)
    required = [
        "Z", "N", "A", "Symbol", "AME_mass_defect_u_from_binding",
        "AME_atomic_mass_u", "AME_atomic_mass_unc_micro_u",
        "Quality_class", "AME_estimated_or_flagged",
    ]
    missing = [c for c in required if c not in df.columns]
    if missing:
        raise ValueError(f"Source missing columns: {missing}")

    for col in (
        "Z", "N", "A", "AME_mass_defect_u_from_binding",
        "AME_atomic_mass_u", "AME_atomic_mass_unc_micro_u",
    ):
        df[col] = pd.to_numeric(df[col], errors="coerce")
    clean = df[
        df["Quality_class"].astype("string").str.lower().eq("clean")
    ].copy()
    clean = clean.dropna(subset=required[:7])
    clean = clean[
        ~clean["AME_estimated_or_flagged"].astype("string").str.lower().isin(
            ["true", "1", "yes"]
        )
    ].copy()
    clean["Z"] = clean["Z"].astype(int)
    clean["N"] = clean["N"].astype(int)
    clean["A"] = clean["A"].astype(int)
    if clean.duplicated(["Z", "N"]).any():
        raise AssertionError("Duplicate (Z,N) keys; refusing ambiguous isotope pairs.")

    rows = []
    element_rows = []
    for (z, symbol), group in clean.groupby(["Z", "Symbol"], sort=True):
        g = group.sort_values(["N", "A"]).reset_index(drop=True)
        by_n = {int(r.N): r for r in g.itertuples(index=False)}
        local = []
        for source in g.itertuples(index=False):
            n0 = int(source.N)
            target = by_n.get(n0 + 2)
            if target is None:
                continue
            d0 = float(source.AME_mass_defect_u_from_binding)
            d2 = float(target.AME_mass_defect_u_from_binding)
            delta_d = d2 - d0
            m0 = float(source.AME_atomic_mass_u)
            m2 = float(target.AME_atomic_mass_u)
            s2n_mass = (m0 + 2.0 * NEUTRON_MASS_U - m2) * MEV_PER_U
            s2n_binding = delta_d * MEV_PER_U
            mass_unc0 = float(source.AME_atomic_mass_unc_micro_u)
            mass_unc2 = float(target.AME_atomic_mass_unc_micro_u)
            sigma_mev = (
                np.hypot(mass_unc0, mass_unc2) * 1e-6 * MEV_PER_U
                if np.isfinite(mass_unc0) and np.isfinite(mass_unc2)
                else np.nan
            )
            crossed = [m for m in MAGIC_N if n0 < m <= n0 + 2]
            if n0 < 20:
                n_region = "N<20"
            elif n0 < 50:
                n_region = "20<=N<50"
            elif n0 < 82:
                n_region = "50<=N<82"
            elif n0 < 126:
                n_region = "82<=N<126"
            else:
                n_region = "N>=126"
            item = {
                "Z": int(z), "Symbol": str(symbol),
                "N_from": n0, "N_to": n0 + 2,
                "A_from": int(source.A), "A_to": int(target.A),
                "Delta_N": 2,
                "D_from_u": d0, "D_to_u": d2,
                "Delta_D2_u": delta_d,
                "S2n_from_binding_MeV": s2n_binding,
                "S2n_from_atomic_masses_MeV": s2n_mass,
                "Difference_mass_vs_binding_MeV": s2n_mass - s2n_binding,
                "Approx_mass_uncertainty_S2n_MeV": sigma_mev,
                "N_start_parity": "even" if n0 % 2 == 0 else "odd",
                "Crosses_magic_N": bool(crossed),
                "Magic_N_crossed": ";".join(map(str, crossed)),
                "N_region": n_region,
                "S2n_positive": bool(s2n_mass > 0),
            }
            rows.append(item)
            local.append(item)

        if local:
            vals = np.asarray([x["Delta_D2_u"] for x in local], dtype=float)
            element_rows.append({
                "Z": int(z), "Symbol": str(symbol),
                "Two_neutron_windows": len(local),
                "Mean_Delta_D2_u": float(np.mean(vals)),
                "Median_Delta_D2_u": float(np.median(vals)),
                "MAE_to_0p008_u": float(np.mean(np.abs(vals - 0.008))),
                "MAE_to_0p012_u": float(np.mean(np.abs(vals - 0.012))),
                "MAE_to_0p016_u": float(np.mean(np.abs(vals - 0.016))),
                "Median_within_0p001_of_0p016": bool(abs(float(np.median(vals)) - 0.016) <= 0.001),
                "Median_closer_to_0p016_than_0p008_and_0p012": bool(
                    abs(float(np.median(vals)) - 0.016)
                    < min(abs(float(np.median(vals)) - 0.008),
                          abs(float(np.median(vals)) - 0.012))
                ),
            })

    pairs = pd.DataFrame(rows)
    elements = pd.DataFrame(element_rows)
    if pairs.empty:
        raise RuntimeError("No valid (Z,N) to (Z,N+2) isotope pairs.")

    # Extend beyond nn pairs. All three comparisons add two nucleons:
    # nn: (Z,N)->(Z,N+2); pp: (Z,N)->(Z+2,N); pn: (Z,N)->(Z+1,N+1).
    # Their binding-defect differences include the actual nuclear structure
    # and Coulomb contribution; they are not assumed to be identical.
    by_zn = {
        (int(row.Z), int(row.N)): row
        for row in clean.itertuples(index=False)
    }
    pair_rows = []
    for source in clean.itertuples(index=False):
        z0, n0 = int(source.Z), int(source.N)
        for pair_type, z1, n1 in (
            ("nn", z0, n0 + 2),
            ("pp", z0 + 2, n0),
            ("pn", z0 + 1, n0 + 1),
        ):
            target = by_zn.get((z1, n1))
            if target is None:
                continue
            delta_d = (
                float(target.AME_mass_defect_u_from_binding)
                - float(source.AME_mass_defect_u_from_binding)
            )
            item = {
                "Pair_type": pair_type,
                "Z_from": z0, "N_from": n0,
                "Z_to": z1, "N_to": n1,
                "Symbol_from": str(source.Symbol),
                "Symbol_to": str(target.Symbol),
                "Delta_D_u": delta_d,
                "Binding_increment_MeV": delta_d * MEV_PER_U,
                "Positive_binding_increment": bool(delta_d > 0),
                "S2n_from_atomic_masses_MeV": np.nan,
                "Mass_vs_binding_difference_MeV": np.nan,
                "Approx_mass_uncertainty_MeV": np.nan,
            }
            if pair_type == "nn":
                m0 = float(source.AME_atomic_mass_u)
                m2 = float(target.AME_atomic_mass_u)
                s2n_mass = (
                    m0 + 2.0 * NEUTRON_MASS_U - m2
                ) * MEV_PER_U
                u0 = float(source.AME_atomic_mass_unc_micro_u)
                u2 = float(target.AME_atomic_mass_unc_micro_u)
                sigma_mev = (
                    np.hypot(u0, u2) * 1e-6 * MEV_PER_U
                    if np.isfinite(u0) and np.isfinite(u2)
                    else np.nan
                )
                item["S2n_from_atomic_masses_MeV"] = s2n_mass
                item["Mass_vs_binding_difference_MeV"] = (
                    s2n_mass - delta_d * MEV_PER_U
                )
                item["Approx_mass_uncertainty_MeV"] = sigma_mev
            pair_rows.append(item)
    pair_comparisons = pd.DataFrame(pair_rows)
    if pair_comparisons.empty:
        raise RuntimeError("No valid nn/pp/pn two-nucleon pair comparisons.")

    pairs.to_csv(OUT / "mass_defect_two_neutron_cumulative_windows.csv",
                 index=False, na_rep="NA", encoding="utf-8-sig")
    elements.to_csv(OUT / "mass_defect_two_neutron_element_summary.csv",
                    index=False, na_rep="NA", encoding="utf-8-sig")
    pair_comparisons.to_csv(
        OUT / "mass_defect_nucleon_pair_comparisons.csv",
        index=False, na_rep="NA", encoding="utf-8-sig"
    )
    matched_wide = pair_comparisons.pivot(
        index=["Z_from", "N_from"], columns="Pair_type", values="Delta_D_u"
    ).dropna(subset=["nn", "pp", "pn"]).reset_index()
    matched_wide["pn_minus_nn_u"] = matched_wide["pn"] - matched_wide["nn"]
    matched_wide["pp_minus_nn_u"] = matched_wide["pp"] - matched_wide["nn"]
    matched_wide["pn_minus_pp_u"] = matched_wide["pn"] - matched_wide["pp"]
    matched_wide.to_csv(
        OUT / "mass_defect_matched_pair_comparisons.csv",
        index=False, na_rep="NA", encoding="utf-8-sig"
    )
    matched_wide[[
        "Z_from", "N_from", "pn_minus_nn_u", "pp_minus_nn_u", "pn_minus_pp_u"
    ]].to_csv(
        OUT / "mass_defect_matched_pair_differences.csv",
        index=False, na_rep="NA", encoding="utf-8-sig"
    )

    all_stats = stats(pairs["Delta_D2_u"])
    even_stats = stats(pairs.loc[pairs["N_start_parity"] == "even", "Delta_D2_u"])
    odd_stats = stats(pairs.loc[pairs["N_start_parity"] == "odd", "Delta_D2_u"])
    shell_stats = stats(pairs.loc[pairs["Crosses_magic_N"], "Delta_D2_u"])
    inside_stats = stats(pairs.loc[~pairs["Crosses_magic_N"], "Delta_D2_u"])
    positive_stats = stats(pairs.loc[pairs["S2n_positive"], "Delta_D2_u"])
    region_stats = {
        name: stats(pairs.loc[pairs["N_region"] == name, "Delta_D2_u"])
        for name in ("N<20", "20<=N<50", "50<=N<82", "82<=N<126", "N>=126")
    }
    pair_type_stats = {
        pair_type: stats(pair_comparisons.loc[
            pair_comparisons["Pair_type"] == pair_type, "Delta_D_u"
        ])
        for pair_type in ("nn", "pp", "pn")
    }
    pair_positive = {
        pair_type: int(pair_comparisons.loc[
            pair_comparisons["Pair_type"] == pair_type,
            "Positive_binding_increment"
        ].sum())
        for pair_type in ("nn", "pp", "pn")
    }
    matched_pair_stats = {
        pair_type: stats(matched_wide[pair_type])
        for pair_type in ("nn", "pp", "pn")
    }
    paired_difference_stats = {}
    paired_rng = np.random.default_rng(160017)
    for label, column in (
        ("pn_minus_nn", "pn_minus_nn_u"),
        ("pp_minus_nn", "pp_minus_nn_u"),
        ("pn_minus_pp", "pn_minus_pp_u"),
    ):
        values = matched_wide[column].to_numpy(float)
        boot_medians = np.empty(5000, dtype=float)
        for b in range(len(boot_medians)):
            sample = paired_rng.choice(values, size=len(values), replace=True)
            boot_medians[b] = np.median(sample)
        low, high = np.quantile(boot_medians, [0.025, 0.975])
        paired_difference_stats[label] = {
            "median": float(np.median(values)),
            "ci_low": float(low),
            "ci_high": float(high),
            "negative": int(np.sum(values < 0)),
            "positive": int(np.sum(values > 0)),
        }

    # Element-balanced analysis: each Z contributes one median, preventing
    # isotope-rich elements from dominating the summary.
    element_medians = elements["Median_Delta_D2_u"].to_numpy(float)
    empirical_median = float(np.median(pairs["Delta_D2_u"]))
    element_empirical_median = float(np.median(element_medians))
    mae_016 = float(np.mean(np.abs(pairs["Delta_D2_u"] - 0.016)))
    mae_opt = float(np.mean(np.abs(pairs["Delta_D2_u"] - empirical_median)))
    elem_mae_016 = float(np.mean(np.abs(element_medians - 0.016)))
    elem_mae_opt = float(np.mean(np.abs(element_medians - element_empirical_median)))

    rng = np.random.default_rng(160016)
    boot = np.empty(10000, dtype=float)
    for i in range(len(boot)):
        sample = rng.choice(element_medians, size=len(element_medians), replace=True)
        boot[i] = np.median(sample)
    ci_low, ci_high = np.quantile(boot, [0.025, 0.975])

    abs_check = np.abs(pairs["Difference_mass_vs_binding_MeV"].to_numpy(float))
    uncertainty = pairs["Approx_mass_uncertainty_S2n_MeV"].dropna().to_numpy(float)
    positive_count = int(pairs["S2n_positive"].sum())
    nonpositive_count = len(pairs) - positive_count

    lines = [
        "# اختبار العيب الكتلي التراكمي وقيمة 0.016u",
        "",
        "## تعريف الاختبار — لا صناديق ولا طوبات",
        "- لا يُعامل 0.016u كطوبة أو كعرض صندوق أو كوحدة تقسيم للكتلة.",
        "- D(Z,N) هو مكافئ عيب الكتلة المستخرج من طاقة الربط الكلية للنواة: D=B/c².",
        "- نقارن نظيرين للعنصر نفسه، مع ثبات Z، أحدهما يملك نيوترونين إضافيين.",
        "- ΔD₂=D(Z,N+2)-D(Z,N)، وهو تغير تراكمي في مكافئ عيب الكتلة.",
        "- فيزيائياً، ΔD₂ يكافئ طاقة فصل نيوترونين S₂n مقسومة على c².",
        "- فُحص S₂n مرة ثانية من الكتل الذرية مباشرة: [M(Z,N)+2mₙ-M(Z,N+2)]c²؛ إلكترونات الذرة تلغى لأن Z ثابت.",
        "",
        "## حجم العينة",
        f"- سجلات الإدخال النظيفة: {len(clean):,} عبر {clean['Z'].nunique():,} عناصر.",
        f"- مقارنات (Z,N) إلى (Z,N+2): {len(pairs):,} عبر {pairs['Z'].nunique():,} عناصر.",
        f"- المقارنات ذات S₂n موجب: {positive_count:,}؛ غير الموجب: {nonpositive_count:,}.",
        "",
        "## النتيجة المجمعة",
        f"- متوسط ΔD₂: {all_stats['mean_u']:.8f}u = {all_stats['mean_u']*MEV_PER_U:.6f}MeV.",
        f"- وسيط ΔD₂: {all_stats['median_u']:.8f}u = {all_stats['median_u']*MEV_PER_U:.6f}MeV.",
        f"- الربيعان 25% و75%: {all_stats['q25_u']:.8f}u إلى {all_stats['q75_u']:.8f}u.",
        f"- 0.016u تكافئ {0.016*MEV_PER_U:.6f}MeV.",
        f"- متوسط الخطأ المطلق عند 0.016u: {mae_016:.8f}u.",
        f"- أفضل ثابت وصفي من حيث MAE على العينة نفسها هو وسيطها {empirical_median:.8f}u؛ MAE عنده {mae_opt:.8f}u.",
        f"- زيادة MAE عند تثبيت القيمة 0.016u بدلاً من وسيط العينة: {(mae_016/mae_opt-1)*100:.3f}%.",
        "",
        "## مقارنة القيم المرشحة",
        "| القيمة | MAE | عدد المقارنات ضمن ±0.001u |",
        "|---:|---:|---:|",
    ]
    for candidate in CANDIDATES:
        key = f"{candidate:.3f}"
        lines.append(
            f"| {candidate:.3f}u | {all_stats[f'mae_to_{key}_u']:.8f}u | "
            f"{all_stats[f'within_0p001_of_{key}']} |"
        )
    lines += [
        "",
        "## مقارنة ثلاثة أنواع من إضافة نوكليونين",
        "| الإضافة | المقارنات | الوسيط | المتوسط | MAE إلى 0.008u | MAE إلى 0.012u | MAE إلى 0.016u | الزيادات الموجبة |",
        "|---|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for pair_type, label in (
        ("nn", "نيوترونان nn"),
        ("pp", "بروتونان pp"),
        ("pn", "بروتون + نيوترون pn"),
    ):
        st = pair_type_stats[pair_type]
        lines.append(
            f"| {label} | {st['n']:,} | {st['median_u']:.8f}u | "
            f"{st['mean_u']:.8f}u | {st['mae_to_0.008_u']:.8f}u | "
            f"{st['mae_to_0.012_u']:.8f}u | {st['mae_to_0.016_u']:.8f}u | "
            f"{pair_positive[pair_type]:,} |"
        )
    lines += [
        "- هذه فروق في مكافئ طاقة الربط عند إضافة زوج نوكليونات إلى نواة مرجعية؛ الاختلاف بين nn وpp وpn يشمل أثر البنية النووية والتنافر الكولومي.",
        "- لا تعني مقارنة الوسيط أن كل زوج يضيف مقداراً ثابتاً، ولا أن كل نوع من الإضافة قابل للاستبدال بالآخر.",
        "",
        "## مقارنة مضبوطة على النواة الابتدائية نفسها",
        f"- عدد النوى الابتدائية (Z,N) التي أمكن منها تكوين مقارنات nn وpp وpn الثلاث معاً: {len(matched_wide):,}.",
        "| الإضافة من نقطة البداية نفسها | الوسيط | المتوسط | MAE إلى 0.008u | MAE إلى 0.012u | MAE إلى 0.016u |",
        "|---|---:|---:|---:|---:|---:|",
    ]
    for pair_type, label in (
        ("nn", "نيوترونان nn"),
        ("pp", "بروتونان pp"),
        ("pn", "بروتون + نيوترون pn"),
    ):
        st = matched_pair_stats[pair_type]
        lines.append(
            f"| {label} | {st['median_u']:.8f}u | {st['mean_u']:.8f}u | "
            f"{st['mae_to_0.008_u']:.8f}u | {st['mae_to_0.012_u']:.8f}u | "
            f"{st['mae_to_0.016_u']:.8f}u |"
        )
    lines += [
        "- هذه مقارنة أقوى من التجميع العام لأنها تستخدم نقطة البداية نفسها لكل أنواع الإضافة؛ لكنها لا تلغي اختلاف البنية النووية للنوى النهائية أو أثر التنافر الكولومي.",
        "",
        "## الفروق المزدوجة على النوى الابتدائية نفسها",
        "| الفرق | وسيط الفرق | فاصل bootstrap 95% | عدد الحالات السالبة/الموجبة |",
        "|---|---:|---:|---:|",
    ]
    for label, description in (
        ("pn_minus_nn", "pn − nn"),
        ("pp_minus_nn", "pp − nn"),
        ("pn_minus_pp", "pn − pp"),
    ):
        st = paired_difference_stats[label]
        lines.append(
            f"| {description} | {st['median']:.8f}u | "
            f"[{st['ci_low']:.8f}, {st['ci_high']:.8f}]u | "
            f"{st['negative']:,} / {st['positive']:,} |"
        )
    lines += [
        "- فواصل bootstrap تعيد سحب نوى البداية المشتركة كوحدات. تبقى بعض التبعية ممكنة لأن نظائر متجاورة قد تشترك في كتل طرفية.",
        "- الانخفاض المزدوج لفرق pp−nn يدعم وجود فرق بنيوي/كولومي بين المسارين، لكنه لا يثبت أن التنافر الكولومي وحده سبب الفرق.",
        "",
        "## اختبار يمنع هيمنة العناصر كثيرة النظائر",
        f"- عدد العناصر ذات المقارنات: {len(elements)}.",
        f"- وسيط وسطاء العناصر: {element_empirical_median:.8f}u.",
        f"- وسيط وسطاء العناصر يقع ضمن ±0.001u من 0.016: "
        f"{int(elements['Median_within_0p001_of_0p016'].sum())}/{len(elements)}.",
        f"- وسيط كل عنصر أقرب إلى 0.016 من 0.008 و0.012 في "
        f"{int(elements['Median_closer_to_0p016_than_0p008_and_0p012'].sum())}/{len(elements)} عنصر.",
        f"- MAE بين وسطاء العناصر عند 0.016u: {elem_mae_016:.8f}u؛ "
        f"وعند وسيط وسطاء العناصر: {elem_mae_opt:.8f}u.",
        f"- زيادة MAE العنصرية عند 0.016u: {(elem_mae_016/elem_mae_opt-1)*100:.3f}%.",
        f"- فاصل bootstrap 95% لوسيط وسطاء العناصر (إعادة سحب العناصر كوحدات): "
        f"{ci_low:.8f}u إلى {ci_high:.8f}u.",
        "",
        "## اختبار الزوجية والقشور النووية",
        format_stats("نوافذ تبدأ بعدد نيوترونات زوجي (أزواج زوجية)", even_stats),
        format_stats("نوافذ تبدأ بعدد نيوترونات فردي (أزواج فردية)", odd_stats),
        format_stats("نوافذ تعبر أعداداً سحرية N", shell_stats),
        format_stats("نوافذ داخل المجال بين الأعداد السحرية", inside_stats),
        "",
        "## النتائج حسب مجال N",
    ]
    for name, result in region_stats.items():
        lines.append(format_stats(name, result))
    lines += [
        "",
        "## التحقق المستقل من الكتل الذرية",
        f"- وسيط الفرق المطلق بين S₂n من الكتل الذرية وS₂n من طاقة الربط: "
        f"{np.median(abs_check):.8f}MeV.",
        f"- المئين 95 للفرق المطلق: {np.quantile(abs_check, 0.95):.8f}MeV.",
        f"- أكبر فرق مطلق: {np.max(abs_check):.8f}MeV.",
        f"- عدم اليقين التقريبي الوسيط لـS₂n من أخطاء الكتل الذرية: "
        f"{np.median(uncertainty):.8f}MeV؛ المئين 95: {np.quantile(uncertainty, 0.95):.8f}MeV.",
        f"- المقارنات ذات عدم يقين تقريبي لا يتجاوز 0.1MeV: "
        f"{int(np.sum(uncertainty <= 0.1))}/{len(uncertainty)}.",
        "- عدم اليقين محسوب بجذر مجموع مربعي عدم يقيني الكتلتين، مع افتراض عدم وجود تغاير بينهما؛ لذلك هو تقريب.",
        "",
        "## الحكم العلمي الحالي",
        "- توجد إشارة عددية حقيقية تستحق المتابعة: وسيط التغير التراكمي على خطوتين نيوترونيتين قريب من 0.016u، كما أن التحليل المتوازن على مستوى العناصر يعطي وسيطاً قريباً منها.",
        "- القيمة 0.016u ليست ثابتاً عاماً مثبتاً: التوزيع واسع، وتختلف النتائج باختلاف مجال N والقشور النووية.",
        "- كون 0.016u قريباً من وسيط العينة يعني أنه يلخص مقياساً مركزياً جيداً؛ ولا يثبت وحده وجود كمّ فيزيائي خاص، لأن أي قيمة قريبة من الوسيط ستعطي خطأً قريباً.",
        "- العيب الكتلي مكافئ كتلي لطاقة الربط. القوى والتفاعلات النووية هي التي تنتج الحالة المرتبطة؛ لا يصح مساواة العيب الكتلي نفسه بالقوة.",
        "- هذا الاختبار لا يثبت أن 0.016 هو منشأ القوة النووية، ولا يثبت أن كل رابط أو كل نواة يحمل هذا المقدار.",
        "",
        "## الملفات الناتجة",
        "- mass_defect_two_neutron_cumulative_windows.csv",
        "- mass_defect_two_neutron_element_summary.csv",
        "- mass_defect_nucleon_pair_comparisons.csv",
        "- mass_defect_matched_pair_comparisons.csv",
        "- mass_defect_matched_pair_differences.csv",
        "- report_ar_mass_defect_016_cumulative.md",
    ]
    (OUT / "report_ar_mass_defect_016_cumulative.md").write_text(
        "\n".join(lines) + "\n", encoding="utf-8"
    )
    print("\n".join(lines))
    print("CUMULATIVE MASS-DEFECT 0.016 TEST DEFINITION COMPLETED")


if __name__ == "__main__":
    main()
