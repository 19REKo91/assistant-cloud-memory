#!/usr/bin/env python3
"""Exact phase-shift null test for Binary Box mass-doubling boundaries."""
from __future__ import annotations
import argparse, csv, json
from collections import defaultdict
from pathlib import Path
import math

def read_csv(path):
    with path.open(encoding="utf-8-sig",newline="") as f:
        return list(csv.DictReader(f))

def flag(x):
    return str(x).strip().lower() in {"true","1","yes"}

def write_csv(path,rows):
    if not rows:
        path.write_text("",encoding="utf-8")
        return
    with path.open("w",encoding="utf-8-sig",newline="") as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)

def frac(x):
    return x-math.floor(x)

def metrics(zs,lo,hi,phase):
    crossed=[]
    for z,a,b in zip(zs,lo,hi):
        if math.floor(b-phase)!=math.floor(a-phase):
            crossed.append(z)
    runs=[]
    for z in crossed:
        if not runs or z>runs[-1][-1]+1:
            runs.append([z])
        else:
            runs[-1].append(z)
    return {
        "crossing_elements":len(crossed),
        "consecutive_Z_runs":len(runs),
        "maximum_run_length":max((len(x) for x in runs),default=0),
        "crossing_Z":";".join(map(str,crossed)),
        "run_lengths":";".join(str(len(x)) for x in runs)
    }

def analyze(name,rows,b):
    grouped=defaultdict(list)
    for r in rows:
        grouped[int(r["Z"])].append(float(r["mass_u"]))
    zs=sorted(grouped)
    lo=[];hi=[]
    for z in zs:
        xs=[math.log2(m/b) for m in grouped[z]]
        lo.append(min(xs));hi.append(max(xs))
    observed=metrics(zs,lo,hi,0.0)

    # A phase shift delta corresponds to b' = b * 2**delta.
    # The crossing pattern can change only when delta crosses a fractional
    # part of an element's minimum or maximum log2(M/b).
    points={0.0,1.0}
    for a,c in zip(lo,hi):
        points.add(frac(a));points.add(frac(c))
    points=sorted(points)
    intervals=[]
    for left,right in zip(points,points[1:]):
        if right-left<=1e-14:
            continue
        mid=(left+right)/2
        m=metrics(zs,lo,hi,mid)
        intervals.append({
            "dataset":name,"phase_start":left,"phase_end":right,
            "phase_midpoint":mid,"phase_interval_weight":right-left,
            **m
        })
    if not intervals:
        raise RuntimeError(f"No phase intervals for {name}")
    weight_sum=sum(x["phase_interval_weight"] for x in intervals)
    if abs(weight_sum-1.0)>1e-10:
        raise RuntimeError(f"Phase weights do not sum to 1 for {name}: {weight_sum}")

    metric_names=["crossing_elements","consecutive_Z_runs","maximum_run_length"]
    summaries={}
    for metric in metric_names:
        obs=observed[metric]
        mean=sum(x[metric]*x["phase_interval_weight"] for x in intervals)
        p_ge=sum(x["phase_interval_weight"] for x in intervals if x[metric]>=obs)
        p_le=sum(x["phase_interval_weight"] for x in intervals if x[metric]<=obs)
        summaries[metric]={
            "observed_at_original_phase":obs,
            "phase_null_mean":mean,
            "exact_phase_probability_ge_observed":p_ge,
            "exact_phase_probability_le_observed":p_le
        }
    return {
        "dataset":name,"elements_in_dataset":len(zs),
        "nuclide_rows":len(rows),"phase_intervals":len(intervals),
        "observed_crossing_Z":observed["crossing_Z"],
        "observed_run_lengths":observed["run_lengths"],
        "observed":summaries
    },intervals

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--positions",required=True,type=Path)
    ap.add_argument("--crosswalk",required=True,type=Path)
    ap.add_argument("--out-dir",required=True,type=Path)
    ap.add_argument("--b",type=float,default=0.01691)
    args=ap.parse_args()
    positions=read_csv(args.positions)
    crosswalk=read_csv(args.crosswalk)
    stable={(int(r["Z"]),int(r["A"])) for r in crosswalk if flag(r["is_stable_by_NUBASE"])}
    datasets={
        "all_numeric_AME":positions,
        "nonestimated_AME":[r for r in positions if not flag(r["AME_mass_estimated"])],
        "NUBASE_stable_only":[r for r in positions if (int(r["Z"]),int(r["A"])) in stable]
    }
    summaries=[];all_intervals=[]
    for name,rows in datasets.items():
        summary,intervals=analyze(name,rows,args.b)
        summaries.append(summary);all_intervals.extend(intervals)

    out={
        "b_u":args.b,
        "method":"Exact phase sweep over delta in [0,1), with b_prime=b*2**delta. The interval partition uses all fractional parts of each element's min and max log2(M/b), so crossing metrics are constant within each interval.",
        "interpretation":"This tests whether the observed crossing count and Z-clustering are unusual for the selected phase of the factor-of-two grid, while holding every isotope mass and element assignment fixed. It does not test whether the factor-of-two grid itself is physically meaningful.",
        "datasets":summaries
    }
    args.out_dir.mkdir(parents=True,exist_ok=True)
    (args.out_dir/"box_boundary_phase_null_summary.json").write_text(json.dumps(out,indent=2,ensure_ascii=False),encoding="utf-8")
    write_csv(args.out_dir/"box_boundary_phase_null_intervals.csv",all_intervals)
    lines=[
        "# Exact phase-shift null test for Binary Box boundaries",
        "",
        f"Base b = {args.b} u. The test sweeps delta across [0,1), equivalent to shifting b to b' = b × 2^delta while preserving the factor-of-two grid.",
        "",
        "The phase partition is exact for the chosen mass table: crossing metrics change only at fractional parts of each element's minimum or maximum log2(M/b). Each open interval is evaluated once and weighted by its width. This is not a Monte Carlo p-value.",
        "",
        "## Results",
        ""
    ]
    for s in summaries:
        lines += [
            f"### {s['dataset']}",
            "",
            f"- Elements represented: {s['elements_in_dataset']}; nuclide rows: {s['nuclide_rows']}; phase intervals: {s['phase_intervals']}",
            f"- Observed crossing Z: {s['observed_crossing_Z']}",
            f"- Observed consecutive run lengths: {s['observed_run_lengths']}",
            "",
            "| Metric | Observed at original b | Mean across phases | Exact phase probability ≥ observed | Exact phase probability ≤ observed |",
            "|---|---:|---:|---:|---:|"
        ]
        labels=[
            ("crossing_elements","Elements crossing boxes"),
            ("consecutive_Z_runs","Consecutive Z runs"),
            ("maximum_run_length","Maximum run length")
        ]
        for key,label in labels:
            m=s["observed"][key]
            lines.append(f"| {label} | {m['observed_at_original_phase']} | {m['phase_null_mean']:.4f} | {m['exact_phase_probability_ge_observed']:.4f} | {m['exact_phase_probability_le_observed']:.4f} |")
        lines.append("")
    lines += [
        "## Interpretation",
        "",
        "A small phase probability in a pre-specified tail could indicate that the selected b phase yields an unusual crossing pattern relative to other phases of the same doubling grid. The three metrics are related and are reported descriptively; they are not independent confirmatory tests.",
        "",
        "The null keeps the measured nuclide masses, their element assignments, and the factor-of-two spacing fixed. It changes only the grid phase. It therefore asks whether this particular placement of the boundaries is special, not whether any factor-of-two structure is physically justified.",
        "",
        "No phase result by itself establishes a nuclear mechanism, predicts stability, or validates b as a physical constant."
    ]
    (args.out_dir/"box_boundary_phase_null_report.md").write_text("\n".join(lines)+"\n",encoding="utf-8")
    print(json.dumps(out,indent=2,ensure_ascii=False))

if __name__=="__main__":
    main()
