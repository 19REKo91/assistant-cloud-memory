#!/usr/bin/env python3
"""Grouped held-out ablation of Binary Box coordinates P, P_Z and P_pi.

Inputs are the two CSV files from the AME2020 full-isotope audit artifact:
  ame2020_all_nuclide_box_positions.csv
  ame2020_nubase2020_ground_state_crosswalk.csv

P_Z uses the current v6.1.1 definition and magic-Z list [2,8,20,28,50,82].
P_pi is +1 for even N and -1 for odd N. No model constants are changed.
"""
from __future__ import annotations
import argparse, json, re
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
MAGIC_Z = np.array([2, 8, 20, 28, 50, 82])
MAGIC_N = np.array([2, 8, 20, 28, 50, 82, 126, 184])
BASE = ("Z","N","Z2","N2","ZN","evenZ","evenN","dZmagic","dNmagic")
MODELS = {
    "A_base": BASE,
    "B_base_plus_P": BASE + ("P",),
    "C_base_plus_PZ": BASE + ("P_Z",),
    "D_base_plus_Ppi": BASE + ("P_pi",),
    "E_base_plus_all_coordinates": BASE + ("P","P_Z","P_pi"),
}
NUMERIC_HALF_LIFE = re.compile(r"^\\s*[+-]?(?:\\d+(?:\\.\\d*)?|\\.\\d+)(?:[Ee][+-]?\\d+)?\\s*$")

def as_bool(s):
    if s.dtype == bool: return s
    return s.astype(str).str.strip().str.lower().isin({"true","1","yes"})

def prepare(positions, crosswalk):
    p = pd.read_csv(positions)
    c = pd.read_csv(crosswalk)
    d = p.merge(c[["Z","A","is_stable_by_NUBASE"]], on=["Z","A"], how="left", validate="one_to_one")
    if d.is_stable_by_NUBASE.isna().any():
        raise ValueError("Missing NUBASE ground-state stability labels")
    d["stable"] = as_bool(d.is_stable_by_NUBASE).astype(int)
    d["AME_mass_estimated"] = as_bool(d["AME_mass_estimated"])
    d["evenZ"] = (d.Z % 2 == 0).astype(int)
    d["evenN"] = (d.N % 2 == 0).astype(int)
    d["dZmagic"] = [int(np.min(np.abs(MAGIC_Z-z))) for z in d.Z]
    d["dNmagic"] = [int(np.min(np.abs(MAGIC_N-n))) for n in d.N]
    d["Z2"], d["N2"], d["ZN"] = d.Z**2, d.N**2, d.Z*d.N
    # Nearest-magic tie resolves to the smaller magic number, matching v6.1.1.
    nearest = np.array([min(MAGIC_Z, key=lambda m:(abs(int(z)-int(m)), int(m))) for z in d.Z])
    d["P_Z"] = 100.0*(d.Z-nearest)/nearest
    d["P_pi"] = np.where(d.N % 2 == 0, 1, -1)
    d["P"] = d["P_percent"]
    return d

def evaluate(frame, features, seed):
    X = frame.loc[:,features].astype(float).to_numpy()
    y = frame.stable.to_numpy()
    groups = frame.Z.to_numpy()
    cv = GroupKFold(n_splits=5, shuffle=True, random_state=seed)
    truth, prob = [], []
    for tr, te in cv.split(X,y,groups):
        model = make_pipeline(StandardScaler(), LogisticRegression(C=1.0,max_iter=5000))
        model.fit(X[tr],y[tr])
        prob.extend(model.predict_proba(X[te])[:,1]); truth.extend(y[te])
    return np.array([log_loss(truth,prob), brier_score_loss(truth,prob), roc_auc_score(truth,prob)])

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--positions",required=True,type=Path)
    ap.add_argument("--crosswalk",required=True,type=Path)
    ap.add_argument("--out-dir",required=True,type=Path)
    args=ap.parse_args(); args.out_dir.mkdir(parents=True,exist_ok=True)
    d=prepare(args.positions,args.crosswalk)
    strict=(d.NUBASE_half_life_text.astype(str).str.strip().eq("stbl") |
            d.NUBASE_half_life_text.astype(str).str.match(NUMERIC_HALF_LIFE))
    cohorts={
      "all_3557":d,
      "nonestimated_2549":d.loc[~d.AME_mass_estimated].copy(),
      "strict_2519":d.loc[(~d.AME_mass_estimated)&strict].copy(),
    }
    summary={"method":"5-fold GroupKFold grouped by Z; seeds 13,29,47; StandardScaler fit inside fold; LogisticRegression L2 C=1",
             "sklearn_version":sklearn.__version__,"base_features":list(BASE),
             "models":{k:list(v) for k,v in MODELS.items()},"cohorts":{}}
    rows=[]
    for name,frame in cohorts.items():
        cr={"n":len(frame),"elements":int(frame.Z.nunique()),"stable":int(frame.stable.sum()),"models":{}}
        for model_name,features in MODELS.items():
            runs=np.array([evaluate(frame,features,s) for s in SEEDS])
            mean=runs.mean(0); sd=runs.std(0,ddof=1)
            cr["models"][model_name]={"mean":mean.tolist(),"sd":sd.tolist(),"runs":runs.tolist()}
            rows.append({"cohort":name,"n":len(frame),"elements":frame.Z.nunique(),
                         "stable":int(frame.stable.sum()),"model":model_name,
                         "log_loss_mean":mean[0],"log_loss_sd":sd[0],
                         "brier_mean":mean[1],"brier_sd":sd[1],
                         "roc_auc_mean":mean[2],"roc_auc_sd":sd[2]})
        summary["cohorts"][name]=cr
    pd.DataFrame(rows).to_csv(args.out_dir/"coordinate_ablation_metrics.csv",index=False)
    (args.out_dir/"coordinate_ablation_summary.json").write_text(json.dumps(summary,indent=2),encoding="utf-8")
    print(json.dumps(summary,indent=2))

if __name__=="__main__": main()
