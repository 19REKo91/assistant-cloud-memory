#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Independent whole-dataset test v1.1 of Binary Box P across NUBASE2020 ground states.

This script does not change model constants or equations. It maps the dominant
single-step alpha/beta decay modes to ground-state daughters when present, and
enumerates same-A isobar pairs. Ground-state daughter mapping is an explicit
approximation: decays feeding excited/isomeric states are not resolved here.
"""
import csv, math, os, re, statistics
from collections import defaultdict, Counter

BASE = "PROJECTS/nuclear-isotope-audit/outputs/nubase2020_v3_1_published"
INPUT = os.path.join(BASE, "nubase_ground_states_v3_1.csv")
OUT = "PROJECTS/nuclear-isotope-audit/outputs/decay_geometry_test_v1"
os.makedirs(OUT, exist_ok=True)

MODE_RE = re.compile(r"(?:^|;)\s*(A|B-|B\+|EC)(?=\s*(?:[=~<>]|$))\s*([=~<>])?\s*([0-9]+(?:\.[0-9]+)?(?:[eE][+-]?[0-9]+)?)")

def fnum(v):
    try:
        x=float(v)
        return x if math.isfinite(x) else None
    except (TypeError,ValueError):
        return None

def read_rows():
    with open(INPUT, newline="", encoding="utf-8-sig") as f:
        rows=list(csv.DictReader(f))
    for r in rows:
        for k in ("A","Z","Atomic_Mass_u","P_percent","Box_n","Half_Life_Seconds"):
            r[k+"_num"]=fnum(r.get(k))
    return rows

def daughter_key(r, mode):
    a,z=int(r["A_num"]),int(r["Z_num"])
    if mode=="A": return (z-2,a-4)
    if mode=="B-": return (z+1,a)
    if mode in ("B+","EC"): return (z-1,a)
    return None

def summarize(vals):
    if not vals: return {"n":0,"mean":None,"median":None,"sd":None,"min":None,"max":None}
    return {"n":len(vals),"mean":statistics.mean(vals),"median":statistics.median(vals),
            "sd":statistics.stdev(vals) if len(vals)>1 else 0.0,"min":min(vals),"max":max(vals)}

def main():
    rows=read_rows()
    ground=[r for r in rows if r.get("State_Type")=="GROUND" and r["A_num"] is not None and r["Z_num"] is not None]
    bykey={(int(r["Z_num"]),int(r["A_num"])):r for r in ground}
    transitions=[]
    parsed_modes=Counter()
    unmatched=Counter()
    for p in ground:
        if p["Atomic_Mass_u_num"] is None or p["P_percent_num"] is None: continue
        raw=p.get("Decay_Modes","")
        for m in MODE_RE.finditer(raw):
            mode,qual,branch=m.group(1),m.group(2) or "",m.group(3)
            parsed_modes[mode]+=1
            key=daughter_key(p,mode)
            if key is None or key[0]<0 or key[1]<1:
                unmatched[mode+":invalid_daughter"]+=1; continue
            d=bykey.get(key)
            if d is None or d["Atomic_Mass_u_num"] is None or d["P_percent_num"] is None:
                unmatched[mode+":daughter_missing_or_no_mass"]+=1; continue
            dp=d["P_percent_num"]-p["P_percent_num"]
            same_box=(p["Box_n_num"] is not None and p["Box_n_num"]==d["Box_n_num"])
            transitions.append({
                "Parent":p["Nuclide"],"Daughter_ground_state":d["Nuclide"],
                "Mode":mode,"Branch_raw":qual+branch,
                "Parent_Z":int(p["Z_num"]),"Parent_A":int(p["A_num"]),
                "Parent_Box":p.get("Box_n",""),"Daughter_Box":d.get("Box_n",""),
                "Same_Box":same_box,"Parent_P_percent":p["P_percent_num"],
                "Daughter_P_percent":d["P_percent_num"],"Delta_P_points":dp,
                "Parent_Mass_u":p["Atomic_Mass_u_num"],"Daughter_Mass_u":d["Atomic_Mass_u_num"],
                "Delta_Mass_u":d["Atomic_Mass_u_num"]-p["Atomic_Mass_u_num"],
                "Parent_Mass_Status":p.get("Mass_Status",""),
                "Daughter_Mass_Status":d.get("Mass_Status",""),
                "Parent_Half_Life_Status":p.get("Half_Life_Status",""),
                "Parent_Half_Life_s":p.get("Half_Life_Seconds",""),
            })
    trans_path=os.path.join(OUT,"ground_state_alpha_beta_transitions.csv")
    with open(trans_path,"w",newline="",encoding="utf-8-sig") as f:
        cols=list(transitions[0]) if transitions else ["Parent","Daughter_ground_state","Mode"]
        w=csv.DictWriter(f,fieldnames=cols);w.writeheader();w.writerows(transitions)

    # Same-A isobars: every pair of different Z with numerical masses.
    byA=defaultdict(list)
    for r in ground:
        if r["Atomic_Mass_u_num"] is not None and r["P_percent_num"] is not None:
            byA[int(r["A_num"])].append(r)
    pairs=[]
    for a,group in sorted(byA.items()):
        group=sorted(group,key=lambda r:int(r["Z_num"]))
        for i in range(len(group)):
            for j in range(i+1,len(group)):
                x,y=group[i],group[j]
                px,py=x["P_percent_num"],y["P_percent_num"]
                cx,cy=100*int(x["Z_num"])/a,100*int(y["Z_num"])/a
                pairs.append({
                    "A":a,"Nuclide_1":x["Nuclide"],"Z_1":int(x["Z_num"]),
                    "P_1_percent":px,"Pcomp_1_percent":cx,
                    "Half_Life_Status_1":x.get("Half_Life_Status",""),
                    "Half_Life_s_1":x.get("Half_Life_Seconds",""),
                    "Nuclide_2":y["Nuclide"],"Z_2":int(y["Z_num"]),
                    "P_2_percent":py,"Pcomp_2_percent":cy,
                    "Half_Life_Status_2":y.get("Half_Life_Status",""),
                    "Half_Life_s_2":y.get("Half_Life_Seconds",""),
                    "Abs_Delta_P_points":abs(py-px),
                    "Abs_Delta_Pcomp_points":abs(cy-cx),
                    "Mass_Status_1":x.get("Mass_Status",""),
                    "Mass_Status_2":y.get("Mass_Status",""),
                })
    iso_path=os.path.join(OUT,"same_A_isobar_pairs.csv")
    with open(iso_path,"w",newline="",encoding="utf-8-sig") as f:
        cols=list(pairs[0]) if pairs else ["A","Nuclide_1","Nuclide_2"]
        w=csv.DictWriter(f,fieldnames=cols);w.writeheader();w.writerows(pairs)

    # Compare stable nuclides with radioactive nuclides having numeric half-lives
    # within the same mass number A. This is descriptive, not held-out prediction.
    stable_pairs=[]
    for p in pairs:
        s1=p["Half_Life_Status_1"]=="STABLE"
        s2=p["Half_Life_Status_2"]=="STABLE"
        r1=p["Half_Life_Status_1"]=="NUMERIC_REPORTED"
        r2=p["Half_Life_Status_2"]=="NUMERIC_REPORTED"
        if not ((s1 and r2) or (s2 and r1)):
            continue
        first=s1
        stable_pairs.append({
            "A":p["A"],
            "Stable_Nuclide":p["Nuclide_1"] if first else p["Nuclide_2"],
            "Radioactive_Nuclide":p["Nuclide_2"] if first else p["Nuclide_1"],
            "Stable_minus_Radioactive_P_points":
                (p["P_1_percent"]-p["P_2_percent"]) if first else (p["P_2_percent"]-p["P_1_percent"]),
            "Stable_minus_Radioactive_Pcomp_points":
                (p["Pcomp_1_percent"]-p["Pcomp_2_percent"]) if first else (p["Pcomp_2_percent"]-p["Pcomp_1_percent"]),
        })
    stable_path=os.path.join(OUT,"stable_vs_radioactive_isobars.csv")
    with open(stable_path,"w",newline="",encoding="utf-8-sig") as f:
        cols=list(stable_pairs[0]) if stable_pairs else ["A","Stable_Nuclide","Radioactive_Nuclide"]
        w=csv.DictWriter(f,fieldnames=cols);w.writeheader();w.writerows(stable_pairs)

    lines=[]
    lines += ["# اختبار هندسة التحلل والنظائر المتساوية — NUBASE2020 v1.1 (corrected decay tokens)",
              "", "## النطاق والمنهج",
              f"- سجلات الحالة الأرضية المقروءة: {len(ground)}.",
              "- استخدمنا الكتل الذرية المحسوبة من فائض الكتلة في NUBASE2020 v3.1، دون تعديل b أو معادلة P.",
              "- حُوّلت أنماط ألفا وبيتا السالبة وبيتا الموجبة والالتقاط الإلكتروني إلى ابنة أرضية متوقعة وفق تغير (A,Z).",
              "- المطابقة مع الابنة الأرضية تقريب هندسي؛ لا تحسم التغذية إلى مستوى مثار أو متماكب.",
              "- فروع التحلل المستخرجة من نص NUBASE لا تعني أن كل فرع هو المسار الوحيد.",
              "- قنوات الانبعاث المتأخر مثل B-n وB-2n وB+2p لا تُحسب كقنوات B- أو B+ مفردة؛ ولا يعيد هذا الاختبار بناء النواتج النهائية بعد انبعاث الجسيمات.",
              "- أُحصيت كل أزواج isobars ذات A نفسه وZ مختلف، مع كتل رقمية.",
              "", "## انتقالات ألفا وبيتا المطابقة",
              f"- عدد انتقالات الأب–الابنة المطابقة: {len(transitions)}.",
              f"- الأنماط التي جرى التقاطها: {dict(parsed_modes)}.",
              f"- حالات عدم المطابقة: {dict(unmatched)}."]
    for mode in ("A","B-","B+","EC"):
        for same in (True,False):
            vals=[t["Delta_P_points"] for t in transitions if t["Mode"]==mode and t["Same_Box"]==same]
            s=summarize(vals)
            lines.append(f"- {mode}, {'داخل الصندوق نفسه' if same else 'عبر حد صندوق'}: n={s['n']}, mean ΔP={s['mean']}, median={s['median']}, SD={s['sd']}, min={s['min']}, max={s['max']}.")
    alpha_same=[t["Delta_P_points"] for t in transitions if t["Mode"]=="A" and t["Same_Box"]]
    alpha_boxes=defaultdict(list)
    for t in transitions:
        if t["Mode"]=="A" and t["Same_Box"]:
            alpha_boxes[t["Parent_Box"]].append(t["Delta_P_points"])

    beta_same=[t["Delta_P_points"] for t in transitions if t["Mode"] in ("B-","B+","EC") and t["Same_Box"]]
    lines += ["", "### تفصيل انتقالات ألفا حسب الصندوق"]
    for box in sorted(alpha_boxes, key=lambda x: int(x)):
        s=summarize(alpha_boxes[box])
        lines.append(f"- الصندوق {box}: n={s['n']}, mean ΔP={s['mean']}, median={s['median']}, SD={s['sd']}, min={s['min']}, max={s['max']}.")
    lines += ["", "### مقارنة مباشرة داخل الصندوق",
              f"- ألفا: {summarize(alpha_same)}",
              f"- بيتا-/بيتا+/EC: {summarize(beta_same)}",
              "- لا يجوز تعميم قيمة انخفاض ألفا واحدة على جميع الصناديق: لأن ΔP يتناسب مع 1/L عندما تبقى النواة داخل الصندوق نفسه.",
              "- عند عبور حد صندوق يتغير L ويعاد ضبط P؛ لذلك تُعرض تلك الانتقالات منفصلة ولا تخلط مع انتقالات الصندوق الثابت."]
    lines += ["", "## النظائر المتساوية في العدد الكتلي",
              f"- عدد أزواج isobars ذات كتل رقمية: {len(pairs)}.",
              f"- عدد أعداد الكتلة A التي ظهر فيها زوج واحد على الأقل: {len(byA)}."]
    near=[p for p in pairs if p["Abs_Delta_P_points"]<=0.01]
    lines.append(f"- الأزواج ذات فرق P لا يتجاوز 0.01 نقطة مئوية (حد وصفي اختياري): {len(near)}.")
    lines.append(f"- وسيط فرق P لجميع الأزواج: {statistics.median([p['Abs_Delta_P_points'] for p in pairs]) if pairs else None}.")
    lines.append(f"- وسيط فرق Pcomp لجميع الأزواج: {statistics.median([p['Abs_Delta_Pcomp_points'] for p in pairs]) if pairs else None}.")
    stable_less=sum(p["Stable_minus_Radioactive_P_points"]<0 for p in stable_pairs)
    stable_greater=sum(p["Stable_minus_Radioactive_P_points"]>0 for p in stable_pairs)
    stable_ties=len(stable_pairs)-stable_less-stable_greater
    comp_higher=sum(p["Stable_minus_Radioactive_Pcomp_points"]>0 for p in stable_pairs)
    comp_lower=sum(p["Stable_minus_Radioactive_Pcomp_points"]<0 for p in stable_pairs)
    lines += ["", "### مقارنة المستقر والمشع داخل العدد الكتلي نفسه",
              f"- الأزواج: {len(stable_pairs)}.",
              f"- P للمستقر أقل/أعلى/مساوٍ: {stable_less}/{stable_greater}/{stable_ties}.",
              f"- Pcomp للمستقر أعلى/أقل: {comp_higher}/{comp_lower}.",
              "- هذا فحص وصفي على البيانات نفسها، وليس اختبار تنبؤ خارج العينة."]
    lines += ["", "## حدود الاستنتاج",
              "- Pcomp=100Z/A يميز حسابياً بين isobars مختلفة Z بحكم التعريف؛ هذا وحده لا يثبت أنه يتنبأ بالاستقرار.",
              "- P داخل الصندوق مشتق خطياً من الكتلة M، لذلك أي علاقة مع نصف العمر يجب مقارنتها بمرجع A وZ والزوجية قبل نسبتها إلى أثر مستقل.",
              "- هذا اختبار توصيف شامل للمطابقات الممكنة في قاعدة NUBASE2020، وليس إعادة بناء كاملة لكل مسارات التحلل أو قياساً سببياً.",
              "- السجلات ذات الكتل الموسومة # تبقى تقديرية؛ ملفات CSV تحفظ حالة الكتلة لكل طرف."]
    with open(os.path.join(OUT,"report.md"),"w",encoding="utf-8") as f:
        f.write("\n".join(lines)+"\n")
    print("\n".join(lines))
    print("TRANSITIONS_CSV="+trans_path)
    print("ISOBARS_CSV="+iso_path)
    print("STABILITY_CSV="+stable_path)

if __name__=="__main__": main()
