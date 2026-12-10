#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Full-table leave-one-element-out validation: P vs A for NUBASE2020 ground states.

Fixed protocol: ground state, unflagged reported mass, numeric positive half-life;
target log10(seconds); training-fold-only standardization; fixed ridge alpha=1.0;
each element held out completely. No hyperparameter search or held-out tuning.
"""
import csv, math, os, statistics
from collections import defaultdict

BASE = "PROJECTS/nuclear-isotope-audit/outputs/nubase2020_v3_1_published"
INPUT = os.path.join(BASE, "nubase_ground_states_v3_1.csv")
OUT = "PROJECTS/nuclear-isotope-audit/outputs/loeo_all_elements_v1"
RIDGE_ALPHA = 1.0

def num(v):
    try:
        x=float(v)
        return x if math.isfinite(x) else None
    except (TypeError, ValueError):
        return None

def solve(a, b):
    n=len(b)
    m=[list(map(float,a[i]))+[float(b[i])] for i in range(n)]
    for col in range(n):
        pivot=max(range(col,n), key=lambda r:abs(m[r][col]))
        if abs(m[pivot][col]) < 1e-12:
            raise ArithmeticError("singular ridge system")
        m[col],m[pivot]=m[pivot],m[col]
        d=m[col][col]
        m[col]=[v/d for v in m[col]]
        for r in range(n):
            if r==col: continue
            q=m[r][col]
            if q: m[r]=[m[r][j]-q*m[col][j] for j in range(n+1)]
    return [m[i][-1] for i in range(n)]

def fit_predict(train, test, feature_names):
    means=[]; scales=[]
    for name in feature_names:
        vals=[r[name] for r in train]
        mu=statistics.mean(vals); sd=statistics.pstdev(vals)
        means.append(mu); scales.append(sd if sd>1e-12 else 1.0)
    ymean=statistics.mean(r["y"] for r in train)
    p=len(feature_names); xtx=[[0.0]*p for _ in range(p)]; xty=[0.0]*p
    for r in train:
        x=[(r[name]-means[j])/scales[j] for j,name in enumerate(feature_names)]
        yy=r["y"]-ymean
        for i in range(p):
            xty[i]+=x[i]*yy
            for j in range(p): xtx[i][j]+=x[i]*x[j]
    for j in range(p): xtx[j][j]+=RIDGE_ALPHA
    beta=solve(xtx,xty)
    return [ymean+sum(((r[name]-means[j])/scales[j])*beta[j] for j,name in enumerate(feature_names)) for r in test]

def mae(actual,pred):
    return sum(abs(a-p) for a,p in zip(actual,pred))/len(actual) if actual else None

def main():
    with open(INPUT,newline="",encoding="utf-8-sig") as f: raw=list(csv.DictReader(f))
    eligible=[]
    excluded={"not_ground":0,"mass_not_unflagged":0,"half_life_not_numeric_positive":0,"invalid_fields":0}
    for r in raw:
        if r.get("State_Type")!="GROUND":
            excluded["not_ground"]+=1; continue
        if r.get("Mass_Status")!="REPORTED_UNFLAGGED":
            excluded["mass_not_unflagged"]+=1; continue
        if r.get("Half_Life_Status")!="NUMERIC_REPORTED":
            excluded["half_life_not_numeric_positive"]+=1; continue
        A,Z,N,P,T=map(num,[r.get("A"),r.get("Z"),r.get("N"),r.get("P_percent"),r.get("Half_Life_Seconds")])
        if T is None or T<=0:
            excluded["half_life_not_numeric_positive"]+=1; continue
        if None in (A,Z,N,P) or Z<=0 or A<=0:
            excluded["invalid_fields"]+=1; continue
        eligible.append({"nuclide":r.get("Nuclide",""),"symbol":r.get("Symbol",""),
            "A":A,"Z":Z,"N":N,"parity_N":float(int(N)%2),"P":P,
            "y":math.log10(T),"half_life_s":T})
    by_element=defaultdict(list)
    for r in eligible: by_element[r["symbol"]].append(r)
    if len(by_element)<3: raise RuntimeError("too few element groups")
    models={"A_Z_parity":["A","Z","parity_N"],"P_Z_parity":["P","Z","parity_N"],
            "A_Z_parity_P":["A","Z","parity_N","P"]}
    predictions=[]; fold_rows=[]
    for held_symbol in sorted(by_element):
        test=by_element[held_symbol]
        train=[r for r in eligible if r["symbol"]!=held_symbol]
        actual=[r["y"] for r in test]
        baseline=[statistics.mean(r["y"] for r in train)]*len(test)
        fold_preds={"train_mean":baseline}
        for model,features in models.items(): fold_preds[model]=fit_predict(train,test,features)
        row={"held_out_element":held_symbol,"n_test":len(test),"train_n":len(train),
             "MAE_train_mean":mae(actual,baseline)}
        for model in models: row["MAE_"+model]=mae(actual,fold_preds[model])
        fold_rows.append(row)
        for i,r in enumerate(test):
            pr={"Nuclide":r["nuclide"],"Element":held_symbol,"A":r["A"],"Z":r["Z"],
                "N_parity":int(r["parity_N"]),"P_percent":r["P"],"log10_half_life_s":r["y"],
                "pred_train_mean":baseline[i]}
            for model in models: pr["pred_"+model]=fold_preds[model][i]
            predictions.append(pr)
    actual=[r["log10_half_life_s"] for r in predictions]
    summary={col:mae(actual,[r[col] for r in predictions]) for col in
             ["pred_train_mean","pred_A_Z_parity","pred_P_Z_parity","pred_A_Z_parity_P"]}
    report=[
        "# Full-table leave-one-element-out validation: P vs A (NUBASE2020)","",
        "## Frozen protocol",
        f"- Input: {INPUT}; ground-state records in source: {len(raw)}.",
        f"- Eligible isotope records: {len(eligible)} across {len(by_element)} elements.",
        "- Eligibility: State_Type=GROUND, Mass_Status=REPORTED_UNFLAGGED, Half_Life_Status=NUMERIC_REPORTED with positive Half_Life_Seconds, valid A/Z/N/P.",
        "- Target: log10(Half_Life_Seconds).",
        "- Each element is held out in turn; all its eligible isotopes are predicted without training on that element.",
        "- Feature standardization is fitted on training data only.",
        f"- Ridge regression with fixed alpha={RIDGE_ALPHA}; no hyperparameter tuning, feature selection, or threshold selection on held-out folds.",
        "- N parity is coded as 0 for even N and 1 for odd N.","",
        "## Aggregate held-out performance (micro-averaged MAE)","",
        "| Model | Features | MAE (dex) | Approx. multiplicative error factor |","|---|---|---:|---:|",
        f"| Training mean | none | {summary['pred_train_mean']:.6f} | {10**summary['pred_train_mean']:.3g} |",
        f"| A/Z/parity | A, Z, parity(N) | {summary['pred_A_Z_parity']:.6f} | {10**summary['pred_A_Z_parity']:.3g} |",
        f"| P/Z/parity | P, Z, parity(N) | {summary['pred_P_Z_parity']:.6f} | {10**summary['pred_P_Z_parity']:.3g} |",
        f"| A/Z/parity/P | A, Z, parity(N), P | {summary['pred_A_Z_parity_P']:.6f} | {10**summary['pred_A_Z_parity_P']:.3g} |",
        "","## Fold-level results","","| Held-out element | n | MAE mean | MAE A/Z/parity | MAE P/Z/parity | MAE A/Z/parity/P |",
        "|---|---:|---:|---:|---:|---:|"
    ]
    for r in fold_rows:
        report.append(f"| {r['held_out_element']} | {r['n_test']} | {r['MAE_train_mean']:.4f} | {r['MAE_A_Z_parity']:.4f} | {r['MAE_P_Z_parity']:.4f} | {r['MAE_A_Z_parity_P']:.4f} |")
    report += ["","## Exclusions and interpretation",
        f"- Excluded non-ground-state rows: {excluded['not_ground']}.",
        f"- Excluded ground-state rows without REPORTED_UNFLAGGED mass: {excluded['mass_not_unflagged']}.",
        f"- Excluded rows without positive numeric half-life: {excluded['half_life_not_numeric_positive']}.",
        f"- Excluded rows with invalid A/Z/N/P: {excluded['invalid_fields']}.",
        "- Retrospective grouped cross-validation on NUBASE2020, not a prospective prediction of nuclides unknown when the model was designed.",
        "- P is computed from mass and box position; this tests whether it improves out-of-element prediction over A/Z/parity, not whether P is physically independent of mass.",
        "- A small change in MAE is not evidence of a new physical mechanism. Large multiplicative error factors indicate weak half-life prediction even if one feature set ranks better.",
        "- This is a separate fixed-protocol evaluation on the wider eligible dataset; do not pool it with the earlier six-element exploratory result.",
        "","## Aggregate result values",
        f"- Records predicted exactly once: {len(predictions)}.",
        f"- Held-out element folds: {len(fold_rows)}.",
        f"- Eligible elements with one or more records: {len(by_element)}."]
    os.makedirs(OUT,exist_ok=True)
    for filename,rows in [("predictions.csv",predictions),("per_element.csv",fold_rows)]:
        with open(os.path.join(OUT,filename),"w",newline="",encoding="utf-8-sig") as f:
            w=csv.DictWriter(f,fieldnames=list(rows[0].keys()));w.writeheader();w.writerows(rows)
    with open(os.path.join(OUT,"report.md"),"w",encoding="utf-8") as f: f.write("\n".join(report)+"\n")
    print("\n".join(report))
    print("PREDICTIONS_CSV="+os.path.join(OUT,"predictions.csv"))
    print("PER_ELEMENT_CSV="+os.path.join(OUT,"per_element.csv"))

if __name__=="__main__": main()
