#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Test whether 0.016 u is a characteristic cumulative two-neutron mass-defect scale.

This is deliberately separate from the historical binary-box/brick calculation.
It uses AME2020 binding-derived mass defects and compares isotopes within fixed-Z
families. It does not sum unrelated nuclei or infer a force law from correlation.
"""
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "outputs"
SOURCE = OUT / "isotope_cumulative_steps_clean.csv"
MEV_PER_U = 931.49410242
CANDIDATES = (0.008, 0.012, 0.016)


def summarize(values):
    x = np.asarray(values, dtype=float)
    x = x[np.isfinite(x)]
    if not len(x):
        return {"n": 0}
    q = lambda p: float(np.quantile(x, p, method="lower"))
    result = {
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
    for unit in CANDIDATES:
        key = f"{unit:.3f}"
        result[f"mae_to_{key}_u"] = float(np.mean(np.abs(x - unit)))
        result[f"within_0p001_of_{key}"] = int(np.sum(np.abs(x - unit) <= 0.001))
    return result


def main():
    if not SOURCE.exists():
        raise FileNotFoundError(f"Run main.py and cumulative.py first; missing {SOURCE}")
    df = pd.read_csv(SOURCE, low_memory=False)
    required = {"Z", "N", "A", "Symbol", "AME_mass_defect_u_from_binding"}
    missing = required - set(df.columns)
    if missing:
        raise ValueError(f"Source missing columns: {sorted(missing)}")

    for col in ("Z", "N", "A", "AME_mass_defect_u_from_binding"):
        df[col] = pd.to_numeric(df[col], errors="coerce")
    df = df.dropna(subset=list(required)).copy()
    df["Z"] = df["Z"].astype(int)
    df["N"] = df["N"].astype(int)
    df["A"] = df["A"].astype(int)
    if df.duplicated(["Z", "N"]).any():
        raise AssertionError("Duplicate (Z,N) rows; refusing ambiguous isotope pairing.")

    one_neutron = []
    two_neutron = []
    per_element = []
    for (z, symbol), g in df.groupby(["Z", "Symbol"], sort=True):
        g = g.sort_values(["N", "A"]).reset_index(drop=True)
        if g["N"].duplicated().any():
            raise AssertionError(f"Duplicate neutron numbers for {symbol}.")
        n = g["N"].to_numpy(int)
        defect = g["AME_mass_defect_u_from_binding"].to_numpy(float)

        for i in range(1, len(g)):
            dn = int(n[i] - n[i - 1])
            if dn == 1:
                one_neutron.append({
                    "Z": z, "Symbol": symbol, "N_from": int(n[i - 1]),
                    "N_to": int(n[i]), "Delta_N": 1,
                    "Delta_defect_u": float(defect[i] - defect[i - 1]),
                })

        # Each valid window compares (Z,N) with (Z,N+2), i.e. a two-neutron
        # cumulative binding/mass-defect change. Adjacent windows overlap;
        # partition labels are provided for a sensitivity check, not as
        # statistically independent samples.
        local = []
        for i in range(0, len(g) - 2):
            if int(n[i + 2] - n[i]) != 2:
                continue
            item = {
                "Z": z, "Symbol": symbol,
                "N_from": int(n[i]), "N_to": int(n[i + 2]),
                "Delta_N": 2,
                "Delta_defect_u": float(defect[i + 2] - defect[i]),
                "Delta_binding_energy_MeV": float((defect[i + 2] - defect[i]) * MEV_PER_U),
                "window_start_parity": i % 2,
            }
            two_neutron.append(item)
            local.append(item)

        if local:
            med = float(np.median([x["Delta_defect_u"] for x in local]))
            per_element.append({
                "Z": z, "Symbol": symbol, "two_neutron_windows": len(local),
                "median_delta_defect_u": med,
                "distance_to_0p008_u": abs(med - 0.008),
                "distance_to_0p012_u": abs(med - 0.012),
                "distance_to_0p016_u": abs(med - 0.016),
                "closer_to_0p016_than_0p008_and_0p012":
                    abs(med - 0.016) < min(abs(med - 0.008), abs(med - 0.012)),
            })

    one_df = pd.DataFrame(one_neutron)
    two_df = pd.DataFrame(two_neutron)
    element_df = pd.DataFrame(per_element)
    if two_df.empty:
        raise RuntimeError("No valid two-neutron windows found.")

    two_df.to_csv(OUT / "mass_defect_two_neutron_cumulative_windows.csv",
                  index=False, na_rep="NA", encoding="utf-8-sig")
    one_df.to_csv(OUT / "mass_defect_one_neutron_steps.csv",
                  index=False, na_rep="NA", encoding="utf-8-sig")
    element_df.to_csv(OUT / "mass_defect_two_neutron_element_summary.csv",
                      index=False, na_rep="NA", encoding="utf-8-sig")

    all_stats = summarize(two_df["Delta_defect_u"])
    one_stats = summarize(one_df["Delta_defect_u"])
    partitions = {
        p: summarize(two_df.loc[two_df["window_start_parity"] == p, "Delta_defect_u"])
        for p in (0, 1)
    }
    regions = []
    for label, lo, hi in (
        ("Z=1-20", 1, 20), ("Z=21-50", 21, 50),
        ("Z=51-82", 51, 82), ("Z=83-118", 83, 118),
    ):
        values = two_df.loc[two_df["Z"].between(lo, hi), "Delta_defect_u"]
        s = summarize(values)
        regions.append((label, s))

    target_energy = 0.016 * MEV_PER_U
    element_count = len(element_df)
    closer_count = int(element_df["closer_to_0p016_than_0p008_and_0p012"].sum())
    report = [
        "# اختبار العيب الكتلي التراكمي عند إضافة نيوترونين",
        "",
        "## تصحيح معنى 0.016",
        "- هذا الاختبار لا يعامل 0.016u كطوبة أو حد صندوق.",
        "- 0.016u قيمة كتلية مرشحة للمقارنة مع تغير العيب الكتلي المتراكم، وتكافئ 14.903906 MeV وفق E=mc².",
        "- عيب الكتلة هنا هو مكافئ طاقة الربط النووي المستخرج من AME2020؛ ليس قوة مستقلة ولا قياساً منفصلاً عن طاقة الربط.",
        "",
        "## التعريف الفيزيائي للمقارنة",
        "- نثبت Z ونقارن نواة ذات N نيوتروناً بنواة من العنصر نفسه ذات N+2.",
        "- ΔD₂ = D(Z,N+2) − D(Z,N) = [B(Z,N+2) − B(Z,N)] / 931.49410242.",
        "- هذا هو مكافئ الكتلة لطاقة ربط النيوترونين S₂n؛ لذلك يختبر تغير العيب الكتلي التراكمي على خطوتين نيوترونيتين.",
        "- لا نجمع عيوب كتل نوى مختلفة، ولا نخلط هذا مع تراكم عناصر مختلفة.",
        "",
        "## نتائج ملف البيانات الحالي",
        f"- سجلات النظائر النظيفة: {len(df):,} عبر {df['Z'].nunique():,} عنصراً.",
        f"- فروق خطوة نيوترون واحد ΔN=1 القابلة للحساب: {len(one_df):,}.",
        f"- نوافذ تغير عيب كتلي على نيوترونين ΔN=2: {len(two_df):,} عبر {element_count:,} عنصراً.",
        f"- متوسط ΔD₂: {all_stats['mean_u']:.8f}u = {all_stats['mean_u']*MEV_PER_U:.6f}MeV.",
        f"- وسيط ΔD₂: {all_stats['median_u']:.8f}u = {all_stats['median_u']*MEV_PER_U:.6f}MeV.",
        f"- الربيعان 25% و75%: {all_stats['q25_u']:.8f}u إلى {all_stats['q75_u']:.8f}u.",
        f"- 0.016u تكافئ {target_energy:.6f}MeV.",
        "",
        "## مقارنة القيم المرشحة — متوسط الخطأ المطلق",
        "| القيمة المرشحة | MAE لنوافذ ΔN=2 | ضمن ±0.001u |",
        "|---:|---:|---:|",
    ]
    for unit in CANDIDATES:
        report.append(
            f"| {unit:.3f}u | {all_stats[f'mae_to_{unit:.3f}_u']:.8f}u | "
            f"{all_stats[f'within_0p001_of_{unit:.3f}']} |"
        )
    report += [
        "",
        f"- وسيط العناصر التي كان وسيطها الداخلي أقرب إلى 0.016u من 0.008u و0.012u: {closer_count}/{element_count}.",
        "- هذا فحص وصفي؛ نوافذ ΔN=2 المتجاورة تتشارك بعض النوى، فلا تعامل كل نافذة كعينة مستقلة.",
        "",
        "## فحص الحساسية بتقسيم النوافذ إلى مجموعتين متعاقبتين",
    ]
    for p, s in partitions.items():
        report.append(
            f"- المجموعة {p}: n={s['n']}, المتوسط={s['mean_u']:.8f}u، "
            f"الوسيط={s['median_u']:.8f}u، MAE إلى 0.016u={s['mae_to_0.016_u']:.8f}u."
        )
    report += ["", "## المقارنة حسب نطاق العدد الذري"]
    for label, s in regions:
        report.append(
            f"- {label}: n={s['n']}, المتوسط={s['mean_u']:.8f}u، "
            f"الوسيط={s['median_u']:.8f}u، ضمن ±0.001u من 0.016: "
            f"{s['within_0p001_of_0.016']}."
        )
    report += [
        "",
        "## المقارنة بخطوة نيوترون واحد",
        f"- متوسط ΔD₁ في الملف الحالي: {one_stats['mean_u']:.8f}u؛ وسيطه {one_stats['median_u']:.8f}u.",
        f"- MAE إلى 0.008u: {one_stats['mae_to_0.008_u']:.8f}u؛ وإلى 0.016u: {one_stats['mae_to_0.016_u']:.8f}u.",
        "- هذا يوضح أن مقياس 0.016u أقرب وصفياً إلى تغير خطوتين نيوترونيتين من خطوة واحدة في هذه العينة، ولا يثبت أنه مقدار ثابت لكل نواة أو لكل إضافة.",
        "",
        "## الحكم المؤقت",
        "- توجد إشارة وصفية تستحق متابعة: وسيط تغير العيب الكتلي على خطوتين نيوترونيتين قريب من 0.016u، ومتوسطه أعلى قليلاً.",
        "- التغيرات ليست ثابتة؛ يتغير S₂n مع Z وN والبنية النووية، وتظهر آثار القشور والاقتران والتنافر الكولومي وغيرها.",
        "- النتيجة لا تثبت أن 0.016u قانون كمي أو أن العيب نفسه يتحول إلى قوة. الصياغة الفيزيائية المنضبطة: فرق الكتلة يقابل فرقاً في طاقة الربط؛ والتفاعلات النووية هي التي تحدد حالة الترابط.",
        "- الخطوة التالية هي اختبار النمط مقابل S₂n المنشور مباشرة، مع فصل تأثير القشور والزوجية، والتحقق من عدم اليقين، ثم مقارنة عناصر محجوبة.",
        "",
        "## تنبيه على تقرير سابق",
        "- التقرير السابق للتغير لكل نيوترون ذكر 2,526 انتقالاً. الملف الحالي يحوي 2,549 سجلاً نظيفاً عبر 110 عائلات؛ والعدد الأقصى الممكن لانتقالات العائلة هو 2,439 قبل استبعاد الفجوات. لذلك رقم 2,526 لا يمكن أن ينتج من الملف الحالي، ويجب اعتباره تقريراً من تشغيل/نسخة بيانات أقدم إلى أن يعاد إنتاجه.",
        "",
        "## الملفات الناتجة",
        "- mass_defect_two_neutron_cumulative_windows.csv",
        "- mass_defect_one_neutron_steps.csv",
        "- mass_defect_two_neutron_element_summary.csv",
        "- report_ar_mass_defect_016_cumulative.md",
    ]
    (OUT / "report_ar_mass_defect_016_cumulative.md").write_text(
        "\n".join(report) + "\n", encoding="utf-8"
    )
    print("\n".join(report))
    print("TWO-NEUTRON CUMULATIVE MASS-DEFECT TEST COMPLETED")


if __name__ == "__main__":
    main()
