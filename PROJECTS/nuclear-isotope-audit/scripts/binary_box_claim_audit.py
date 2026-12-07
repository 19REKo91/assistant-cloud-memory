#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Independent Binary Box v6.2 and scientific-claim audit.
Requirements: Python 3.9+, numpy, pandas, matplotlib.
Run at repository root:
  python PROJECTS/nuclear-isotope-audit/scripts/binary_box_claim_audit.py
Optional:
  --skip-model-run --data PATH --output DIR --folds 5
Does not edit the original model or historical results.
"""
import argparse, itertools, json, os, subprocess, sys
from pathlib import Path
import numpy as np
import pandas as pd

B = 0.01691
U_TO_MEV = 931.49410242
B_MEV = B * U_TO_MEV
Z_LENGTHS = [4, 5, 8, 13, 24, 50]
MAGIC_N = np.array([2, 8, 20, 28, 50, 82, 126, 184], float)
MAGIC_Z = np.array([2, 8, 20, 28, 50, 82], float)

def repo_root():
    for p in [Path.cwd(), *Path.cwd().parents]:
        if ((p / "PROJECTS" / "element-mass-doubling" / "binary_box_model_v6_2.py").is_file()
                and (p / "PROJECTS" / "nuclear-isotope-audit" / "outputs" / "isotope_cumulative_steps_clean.csv").is_file()):
            return p
    raise FileNotFoundError("Run this script from inside the repository.")

def metrics(name, y, pred):
    e = pred - y
    den = np.sum((y - y.mean()) ** 2)
    return {"model": name, "n": int(len(y)),
            "RMSE": float(np.sqrt(np.mean(e ** 2))),
            "MAE": float(np.mean(np.abs(e))),
            "R2": float(1 - np.sum(e ** 2) / den) if den else float("nan")}

def magic_dist(x, magic):
    x = np.asarray(x, float)
    return np.min(np.abs(x[:, None] - magic[None, :]), axis=1)

def run_original(model, out):
    run_dir = out / "v6_2_execution"
    run_dir.mkdir(parents=True, exist_ok=True)
    env = os.environ.copy()
    env["MPLBACKEND"] = "Agg"
    env["MPLCONFIGDIR"] = str(run_dir / "mplconfig")
    p = subprocess.run([sys.executable, str(model)], cwd=run_dir, env=env,
                       text=True, stdout=subprocess.PIPE,
                       stderr=subprocess.STDOUT, timeout=240)
    (run_dir / "v6_2_stdout.log").write_text(p.stdout, encoding="utf-8")
    names = ["binary_box_data_v6_2.csv",
             "01_binary_box_positions_v6_2.png",
             "02_binary_box_map_v6_2.png",
             "03_lead_208_position_v6_2.png",
             "04_composition_bubble_map_v6_2.png"]
    missing = [n for n in names if not (run_dir / n).exists()]
    if p.returncode or missing:
        raise RuntimeError("v6.2 run failed. Log: " + str(run_dir / "v6_2_stdout.log")
                           + "; missing artifacts=" + repr(missing)
                           + "; output tail:\n" + p.stdout[-4000:])
    return run_dir

def audit_v62(path):
    d = pd.read_csv(path)
    required = ["Z","A","M","N","Box(n)","L","U","P(%)","P_comp(%)","P_pi","C_Z(%)"]
    miss = [c for c in required if c not in d]
    if miss:
        raise KeyError("v6.2 CSV missing columns: " + repr(miss))
    z = d.Z.to_numpy(int); a = d.A.to_numpy(int); n = d.N.to_numpy(int)
    m = d.M.to_numpy(float); l = d["L"].to_numpy(float); u = d.U.to_numpy(float)
    box = d["Box(n)"].to_numpy(int)
    cz = []
    sg, sm = 0.0, 0.0
    for gap, mass in zip(u-m, m):
        sg += gap; sm += mass; cz.append(100*sg/sm)
    checks = {
        "118 rows": len(d) == 118,
        "Z exactly 1..118": np.array_equal(z, np.arange(1,119)),
        "L <= M < U": bool(np.all((l <= m) & (m < u))),
        "P formula": bool(np.allclose(d["P(%)"], 100*(m-l)/l)),
        "P_comp formula": bool(np.allclose(d["P_comp(%)"], 100*z/a)),
        "P_pi is neutron parity": bool(np.array_equal(d.P_pi.to_numpy(int), np.where(n%2==0,1,-1))),
        "C_Z cumulative identity": bool(np.allclose(d["C_Z(%)"], cz, rtol=1e-10, atol=1e-10)),
        "C_Z finite": bool(np.isfinite(d["C_Z(%)"].to_numpy(float)).all()),
        "b=0.01691 in L": bool(np.allclose(l, B*2.0**box)),
    }
    return d, checks

def prepare_transitions(raw):
    required = ["Z","A","N","Symbol","Previous_N","Previous_A","Delta_N_from_previous",
                "Has_previous_isotope","Delta_binding_defect_u","AME_atomic_mass_u",
                "AME_match","AME_mass_excess_estimated","Ground_state_candidate"]
    miss = [c for c in required if c not in raw]
    if miss: raise KeyError("Dataset missing columns: " + repr(miss))

    d = raw.copy()
    for col in ["Z","A","N","Previous_N","Previous_A","AME_atomic_mass_u",
                "Delta_N_from_previous","Delta_binding_defect_u"]:
        d[col] = pd.to_numeric(d[col], errors="coerce")

    # Build predecessor lookup from all AME-matched ground-state records,
    # including estimated predecessor masses. The target transition itself
    # retains the established clean-record filter below.
    lookup_rows = d[
        d.AME_match.astype(bool)
        & d.Ground_state_candidate.astype(bool)
        & (d.Z <= 104)
        & np.isfinite(d.AME_atomic_mass_u)
    ].copy()
    previous = lookup_rows[["Z","N","A","AME_atomic_mass_u"]].copy()
    if previous.duplicated(["Z","N"]).any():
        duplicates = previous.loc[previous.duplicated(["Z","N"], keep=False), ["Z","N"]]
        raise ValueError("Multiple eligible ground-state mass records for (Z,N): "
                         + repr(duplicates.head(10).to_dict("records")))
    previous = previous.rename(columns={
        "N":"N_prev_lookup", "A":"A_prev_lookup", "AME_atomic_mass_u":"M_prev"
    })

    # Target rows preserve the clean subset used in the earlier isotope-step audit.
    targets = lookup_rows[~lookup_rows.AME_mass_excess_estimated.astype(bool)].copy()
    d = targets.merge(
        previous,
        left_on=["Z","Previous_N"],
        right_on=["Z","N_prev_lookup"],
        how="left",
        validate="many_to_one"
    )
    d["N_prev"] = d["Previous_N"]
    d["A_prev"] = d["Previous_A"]
    keep = (
        (d.Delta_N_from_previous == 1)
        & d.Has_previous_isotope.astype(bool)
        & np.isfinite(d.Delta_binding_defect_u)
        & np.isfinite(d.M_prev)
        & np.isfinite(d.N_prev)
        & np.isfinite(d.A_prev)
    )
    d = d.loc[keep].copy()

    # Every lagged box feature is calculated from the explicitly matched prior isotope.
    d["n_prev"] = np.floor(np.log2(d.M_prev / B))
    d["L_prev"] = B * 2.0**d.n_prev
    d["P_prev"] = 100*(d.M_prev-d.L_prev)/d.L_prev
    d["Pcomp_prev"] = 100*d.Z/d.A_prev
    d["Ppi_prev"] = np.where(d.N_prev % 2 == 0, 1.0, -1.0)
    d["dNmagic_prev"] = magic_dist(d.N_prev, MAGIC_N)
    d["dZmagic"] = magic_dist(d.Z, MAGIC_Z)
    nearest_z_magic = np.array([min(MAGIC_Z, key=lambda m: (abs(float(z)-m), m)) for z in d.Z], dtype=float)
    d["signed_dZmagic"] = d.Z-nearest_z_magic
    d["PZ_prev"] = 100.0*d["signed_dZmagic"]/nearest_z_magic
    d["Z_sq"] = d.Z**2
    d["Z_cube"] = d.Z**3
    d["Z_fourth"] = d.Z**4
    d["Z_band"] = np.select([d.Z<=4,d.Z<=9,d.Z<=17,d.Z<=30,d.Z<=54,d.Z<=104],
                            [1,2,3,4,5,6], default=0)
    d["Z_even"] = (d.Z%2==0).astype(float)
    d["N_even"] = (d.N%2==0).astype(float)
    d["A_even"] = (d.A%2==0).astype(float)

    d["A_surface"] = d.A**(2.0/3.0)
    d["Coulomb_term"] = d.Z*(d.Z-1.0)/d.A**(1.0/3.0)
    d["Asymmetry_term"] = (d.A-2.0*d.Z)**2/d.A
    d["M_prev_sq"] = d.M_prev**2
    d["M_prev_cube"] = d.M_prev**3
    d["M_prev_fourth"] = d.M_prev**4
    d["log_M_prev"] = np.log(d.M_prev)
    pair_sign = np.where((d.Z%2==0)&(d.N%2==0),1.0,
                         np.where((d.Z%2==1)&(d.N%2==1),-1.0,0.0))
    d["Pairing_term"] = pair_sign*d.A**(-0.75)

    linear_base = ["Z","N","A","N_prev","A_prev","Z_even","N_even","A_even",
                   "dNmagic_prev","dZmagic","signed_dZmagic","Z_sq","Z_cube","Z_fourth"]
    base = linear_base + ["Pcomp_prev","Ppi_prev","A_surface","Coulomb_term","Asymmetry_term","Pairing_term",
                         "M_prev","M_prev_sq","M_prev_cube","M_prev_fourth","log_M_prev"]
    feature_sets = {
        "linear_baseline": linear_base,
        "conventional_baseline": base,
        "linear_plus_Pcomp": linear_base + ["Pcomp_prev"],
        "conventional_plus_P": base + ["P_prev"],
        "conventional_plus_box_index": base + ["n_prev"],
        "conventional_plus_P_and_box": base + ["P_prev","n_prev"],
        "conventional_plus_PZ": base + ["PZ_prev"],
        "conventional_plus_Z_band": base + ["Z_band"],
        "full_coordinates_and_box": base + ["P_prev","n_prev","PZ_prev","Z_band"],
    }
    return d, base, feature_sets

def grouped_ridge(d, features, folds):
    y = d.Delta_binding_defect_u.to_numpy(float)
    X = d[features].to_numpy(float)
    zs = np.sort(d.Z.unique())
    foldmap = {int(z): i % folds for i,z in enumerate(zs)}
    fid = d.Z.map(foldmap).to_numpy(int)
    pred = np.full(len(d), np.nan)
    for f in range(folds):
        tr, te = fid != f, fid == f
        if tr.sum() <= X.shape[1] or not te.any(): continue
        mu, sd = X[tr].mean(0), X[tr].std(0)
        sd[sd==0] = 1
        xt, xv = (X[tr]-mu)/sd, (X[te]-mu)/sd
        ym = y[tr].mean()
        beta = np.linalg.solve(xt.T@xt + 1e-3*np.eye(xt.shape[1]), xt.T@(y[tr]-ym))
        pred[te] = xv@beta + ym
    valid = np.isfinite(pred)
    return metrics("model", y[valid], pred[valid]), pred, valid

def prepare_boundary_frame(raw):
    # Reproduce the original clean adjacent-step subset without requiring
    # a separately available predecessor mass.
    d = raw.copy()
    for col in ["Z","Delta_N_from_previous","Delta_binding_defect_u"]:
        d[col] = pd.to_numeric(d[col], errors="coerce")
    keep = (
        (d.Delta_N_from_previous == 1)
        & d.Has_previous_isotope.astype(bool)
        & d.AME_match.astype(bool)
        & (~d.AME_mass_excess_estimated.astype(bool))
        & d.Ground_state_candidate.astype(bool)
        & np.isfinite(d.Delta_binding_defect_u)
        & (d.Z <= 104)
    )
    return d.loc[keep, ["Z","Delta_binding_defect_u"]].copy()

def boundary_permutation(d):
    z = d.Z.to_numpy(int)
    y = np.abs(d.Delta_binding_defect_u.to_numpy(float))
    overall = y.mean()
    def score(widths):
        start, s = 1, 0.0
        for width in widths:
            stop = start+width-1
            v = y[(z>=start)&(z<=stop)]
            if len(v): s += len(v)*(v.mean()-overall)**2
            start = stop+1
        return s
    obs = score(Z_LENGTHS)
    vals = [score(p) for p in itertools.permutations(Z_LENGTHS)]
    ge = sum(v >= obs-1e-15 for v in vals)
    return {"observed_score":float(obs),"permutations":len(vals),
            "equal_or_greater":int(ge),"p_exact":ge/len(vals),
            "rank_descending":1+sum(v>obs+1e-15 for v in vals)}

def semf_test(raw, folds, min_A):
    d = raw[(raw.AME_match.astype(bool))
            & (~raw.AME_mass_excess_estimated.astype(bool))
            & raw.Ground_state_candidate.astype(bool)].copy()
    d["Binding_energy_total_MeV"] = pd.to_numeric(d.Binding_energy_total_MeV, errors="coerce")
    d = d[np.isfinite(d.Binding_energy_total_MeV) & (pd.to_numeric(d.A,errors="coerce") >= min_A)].copy()
    A, Z = d.A.to_numpy(float), d.Z.to_numpy(float)
    N = A-Z
    pair_sign = np.where((Z%2==0)&(N%2==0),1.0,np.where((Z%2==1)&(N%2==1),-1.0,0.0))
    X = np.column_stack([A,A**(2/3),Z*(Z-1)/A**(1/3),(A-2*Z)**2/A,pair_sign*A**(-0.75)])
    y = d.Binding_energy_total_MeV.to_numpy(float)
    zvals = np.sort(d.Z.unique()); fmap = {int(z):i%folds for i,z in enumerate(zvals)}
    fid = d.Z.map(fmap).to_numpy(int)
    pf, px = np.full(len(d),np.nan), np.full(len(d),np.nan)
    avs = []
    for f in range(folds):
        tr,te = fid!=f,fid==f
        if tr.sum()<=5 or not te.any(): continue
        cf,*_ = np.linalg.lstsq(X[tr],y[tr],rcond=None)
        pf[te] = X[te]@cf
        avs.append(float(cf[0]))
        rest,*_ = np.linalg.lstsq(X[tr,1:],y[tr]-B_MEV*X[tr,0],rcond=None)
        px[te] = B_MEV*X[te,0] + X[te,1:]@rest
    valid = np.isfinite(pf)&np.isfinite(px)
    free = metrics("free aV",y[valid],pf[valid])
    fixed = metrics("aV fixed to b*c2",y[valid],px[valid])
    free["min_A"] = min_A
    fixed["min_A"] = min_A
    return free, fixed, avs, len(d)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--skip-model-run", action="store_true")
    ap.add_argument("--data", type=Path, default=None)
    ap.add_argument("--output", type=Path, default=Path("audit_outputs"))
    ap.add_argument("--folds", type=int, default=5)
    args = ap.parse_args()
    root = repo_root()
    out = args.output if args.output.is_absolute() else root/args.output
    out.mkdir(parents=True,exist_ok=True)
    data_path = args.data or root/"PROJECTS/nuclear-isotope-audit/outputs/isotope_cumulative_steps_clean.csv"
    if not data_path.is_absolute(): data_path = root/data_path
    model_path = root/"PROJECTS/element-mass-doubling/binary_box_model_v6_2.py"
    notes = []
    v62csv = out/"v6_2_execution/binary_box_data_v6_2.csv"
    if not args.skip_model_run:
        if not model_path.exists(): raise FileNotFoundError(model_path)
        run_dir = run_original(model_path,out)
        v62csv = run_dir/"binary_box_data_v6_2.csv"
        notes.append("v6.2 execution: PASS; exit code 0; CSV and four PNG artifacts created.")
    else:
        notes.append("v6.2 execution skipped by option.")
    if v62csv.exists():
        v62, checks = audit_v62(v62csv)
        notes.append("v6.2 CSV integrity:\n"+ "\n".join(
            ("PASS" if v else "FAIL")+" — "+k for k,v in checks.items()))
        v62.to_csv(out/"v6_2_recalculated_check.csv",index=False)
    else:
        notes.append("v6.2 output CSV not found; output integrity tests skipped.")

    raw = pd.read_csv(data_path,low_memory=False)
    boundary_data = prepare_boundary_frame(raw)
    perm = boundary_permutation(boundary_data)
    notes.append(f"Z boundaries: bands 1–4, 5–9, 10–17, 18–30, 31–54, 55–104; "
                 f"clean adjacent transitions={len(boundary_data)}; 720 permutations; "
                 f"p={perm['p_exact']:.6f}; rank={perm['rank_descending']}.")
    trans,base,feature_sets = prepare_transitions(raw)
    notes.append(f"Grouped prediction uses {len(trans)} transitions with an explicitly matched previous ground-state AME mass; "
                 f"{len(boundary_data)-len(trans)} otherwise-clean transitions lacked that predecessor mass and were excluded only from the lagged-feature test.")
    # C_Z is an element-level cumulative coordinate from the selected 118-element v6.2 table.
    if v62csv.exists():
        v62_for_cz = pd.read_csv(v62csv)
        cz_map = dict(zip(v62_for_cz["Z"].astype(int), v62_for_cz["C_Z(%)"].astype(float)))
        trans["C_Z"] = trans["Z"].map(cz_map)
        feature_sets["C_Z_only"] = base + ["C_Z"]
        feature_sets["all_coordinates_plus_CZ"] = feature_sets["full_coordinates_and_box"] + ["C_Z"]

    metric_rows = []
    predictions = {}
    valid_mask = None
    for label, cols in feature_sets.items():
        met, pred, valid = grouped_ridge(trans, cols, args.folds)
        met["model"] = label
        metric_rows.append(met)
        predictions[label] = pred
        if valid_mask is None:
            valid_mask = valid
        elif not np.array_equal(valid_mask, valid):
            raise RuntimeError("Grouped CV models did not use identical held-out rows.")
    metric_table = pd.DataFrame(metric_rows)
    metric_table.to_csv(out/"grouped_prediction_metrics.csv",index=False)
    baseline_rmse = float(metric_table.loc[metric_table.model=="conventional_baseline","RMSE"].iloc[0])
    full_label = "all_coordinates_plus_CZ" if "all_coordinates_plus_CZ" in predictions else "full_coordinates_and_box"
    full_rmse = float(metric_table.loc[metric_table.model==full_label,"RMSE"].iloc[0])
    gain = (baseline_rmse-full_rmse)/baseline_rmse*100
    pred_cols = ["Z","Symbol","A","N","N_prev","A_prev","M_prev","M_prev_sq",
                 "Delta_binding_defect_u","P_prev","n_prev","Pcomp_prev","PZ_prev","Ppi_prev","Z_band"]
    if "C_Z" in trans: pred_cols.append("C_Z")
    pred = trans[pred_cols].copy()
    for label, values in predictions.items():
        pred["pred_"+label] = values
    pred.to_csv(out/"grouped_prediction_rows.csv",index=False)
    notes.append("Grouped Z-holdout prediction (signed Delta_binding_defect_u): "
                 f"{len(feature_sets)} ablation models; baseline RMSE={baseline_rmse:.9g} u; "
                 f"full model ({full_label}) RMSE={full_rmse:.9g} u; "
                 f"RMSE reduction={gain:.3f}%. The conventional baseline includes liquid-drop terms and the raw previous-isotope mass with polynomial/log transforms; "
                 "P and box index are tested as a dyadic re-encoding of that same mass. P_comp and P_pi are included as deterministic composition/parity transforms; "
                 "P_Z, cumulative C_Z and user Z bands are tested beyond polynomial-Z and conventional shell-distance features.")
    semf_results = {}
    semf_rows = []
    for min_A in [20,50,80]:
        free,fixed,avs,nsemf = semf_test(raw,args.folds,min_A)
        semf_results[str(min_A)] = {"free":free,"fixed_b":fixed,"free_aV_folds_MeV":avs}
        semf_rows.extend([free,fixed])
        notes.append(f"SEMF A>={min_A}: b*c^2={B_MEV:.9f} MeV; "
                     f"free aV by held-out-Z fold={','.join(f'{x:.6f}' for x in avs)} MeV; "
                     f"free RMSE={free['RMSE']:.9g} MeV; fixed-b RMSE={fixed['RMSE']:.9g} MeV; "
                     f"rows={nsemf}.")
    pd.DataFrame(semf_rows).to_csv(out/"semf_volume_coefficient_test.csv",index=False)
    comp = raw[["Z","A"]].dropna()
    comp = comp[(comp.A>0)&(comp.Z>0)&(comp.Z<=comp.A)]
    pooled = comp.Z.sum()/comp.A.sum()*100
    mean_ratio = (comp.Z/comp.A).mean()*100
    notes.append(f"Composition diagnostic (not natural-abundance weighted): pooled proton share={pooled:.6f}%; "
                 f"equal-weight mean Z/A={mean_ratio:.6f}%.")
    summary = {"b_u":B,"b_equivalent_MeV":B_MEV,"boundary_permutation":perm,
               "grouped_prediction_metrics":metric_rows,
               "relative_RMSE_change_percent":gain,
               "SEMF_by_min_A":semf_results}
    (out/"audit_summary.json").write_text(
        json.dumps(summary,indent=2,default=lambda value: value.item() if isinstance(value,np.generic) else str(value)),
        encoding="utf-8")
    report = ["# Binary Box Model — Independent Audit","",
              "Execution and arithmetic checks are separate from scientific validation.","",
              f"- b = {B} u = {B_MEV:.9f} MeV under the u-to-MeV conversion.",""]
    for x in notes: report += [x,""]
    report += ["## Interpretation limits","",
      "- A successful v6.2 run proves only that the program executes and emits its expected files.",
      "- The SEMF comparison tests whether fixing the volume coefficient to b*c² predicts held-out Z as well as a freely fitted coefficient; it cannot prove a literal nuclear brick.",
      "- The grouped prediction test holds out whole elements and matches lagged features to the explicit previous ground-state isotope. The conventional baseline includes raw previous mass and smooth polynomial/log transforms; an improvement from P and box index would indicate a useful dyadic representation, not independent new information, because those coordinates are a deterministic re-encoding of the previous mass.",
      "- The Z-boundary permutation test compares the user's fixed band widths against all 720 rearrangements.",
      "- C_Z is checked against the cumulative ratio defined in v6.2. It is not mathematically required to be monotonic: each new element can raise or lower a running weighted ratio. It is not, by itself, a measured mass defect or binding energy.",
      "- The isotope compilation is not an abundance-weighted sample; composition ratios here cannot establish a universal cosmic or nuclear 42/58 law.",
      "- P, P_comp, P_Z and P_pi are not all independent coordinates: several are deterministic transforms of A, Z, N or M. Predictive gain must be interpreted accordingly.",""]
    (out/"binary_box_independent_audit.md").write_text("\n".join(report),encoding="utf-8")
    print("\n".join(report))
    print("\nSaved outputs to:",out)

if __name__=="__main__":
    main()
