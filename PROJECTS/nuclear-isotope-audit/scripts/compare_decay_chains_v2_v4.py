#!/usr/bin/env python3
"""Compare archived v2 dominant paths with the state-aware v4 reconstruction."""
import csv, json
from collections import Counter
from pathlib import Path

def read_csv(path):
    with path.open(encoding="utf-8",newline="") as f:
        return list(csv.DictReader(f))

def classify(v2,v4):
    old=v2["End_Reason"]
    new=v4["Terminal_Status"]
    old_end=v2["Endpoint_Nuclide"]
    new_end=v4["End_Nuclide"]
    if new=="STABLE":
        if old=="stable":
            return "SAME_STABLE_ENDPOINT" if old_end==new_end else "DIFFERENT_STABLE_ENDPOINT"
        return "V4_STABLE_V2_OTHER"
    if new=="TERMINAL_SF":
        return "BOTH_SF" if old=="fission_or_SF" else "V4_SF_V2_OTHER"
    if new=="TERMINAL_SYMMETRIC_ALPHA_SPLIT":
        return "V4_EXPLICIT_SYMMETRIC_SPLIT"
    if new=="NO_QUANTIFIED_OUTCOME":
        return "BOTH_NO_QUANTIFIED" if old=="No_Quantified_Outcome" else "V4_NO_QUANTIFIED_V2_OTHER"
    if new=="REVIEW_REQUIRED":
        return "V4_REVIEW_REQUIRED"
    if new=="UNRESOLVED_SELECTION":
        if old in ("stable","fission_or_SF"):
            return "V4_CONSERVATIVE_STOP_BEFORE_V2_TERMINAL"
        if old=="No_Quantified_Outcome":
            return "V4_UNRESOLVED_V2_NO_QUANTIFIED"
        return "BOTH_UNRESOLVED_DIFFERENT_CLASS"
    return "OTHER"

def compare_rows(v2_rows,v4_rows):
    old={x["Start_Nuclide"]:x for x in v2_rows}
    new={x["Start_Nuclide"]:x for x in v4_rows}
    if len(old)!=len(v2_rows) or len(new)!=len(v4_rows):
        raise ValueError("Duplicate start nuclide IDs")
    if set(old)!=set(new):
        raise ValueError(f"Start-set mismatch: v2_only={sorted(set(old)-set(new))[:10]}, v4_only={sorted(set(new)-set(old))[:10]}")
    result=[]
    for name in sorted(old):
        a,b=old[name],new[name]
        v2_steps=int(a["Step_Count"]);v4_steps=int(b["Steps"])
        result.append({"Start_Nuclide":name,"V2_Endpoint":a["Endpoint_Nuclide"],
            "V2_End_Reason":a["End_Reason"],"V2_Steps":v2_steps,
            "V4_Endpoint":b["End_Nuclide"],"V4_End_State":b["End_State"],
            "V4_Terminal_Status":b["Terminal_Status"],"V4_Stop_Selection_Status":b["Stop_Selection_Status"],
            "V4_Steps":v4_steps,"Step_Delta_V4_minus_V2":v4_steps-v2_steps,
            "Comparison_Class":classify(a,b)})
    return result

def main():
    root=Path(__file__).resolve().parents[1]
    out=root/"outputs"
    v2_summary=read_csv(out/"decay_chain_summary_v2.csv")
    v2_steps=read_csv(out/"decay_chain_steps_v2.csv")
    v4_summary=read_csv(out/"decay_chains_v4_summary.csv")
    v4_steps=read_csv(out/"decay_chains_v4_steps.csv")
    rows=compare_rows(v2_summary,v4_summary)
    v2_count=sum(int(x["Step_Count"]) for x in v2_summary)
    v4_count=sum(int(x["Steps"]) for x in v4_summary)
    if v2_count!=len(v2_steps): raise SystemExit(f"v2 summary/steps mismatch: {v2_count}!={len(v2_steps)}")
    if v4_count!=len(v4_steps): raise SystemExit(f"v4 summary/steps mismatch: {v4_count}!={len(v4_steps)}")
    classes=Counter(x["Comparison_Class"] for x in rows)
    v2_reasons=Counter(x["End_Reason"] for x in v2_summary)
    v4_reasons=Counter(x["Terminal_Status"] for x in v4_summary)
    deltas=[x["Step_Delta_V4_minus_V2"] for x in rows]
    report={"start_nuclides_compared":len(rows),"v2_step_rows":len(v2_steps),
        "v4_step_rows":len(v4_steps),"v2_end_reason_counts":dict(sorted(v2_reasons.items())),
        "v4_terminal_status_counts":dict(sorted(v4_reasons.items())),
        "comparison_class_counts":dict(sorted(classes.items())),
        "same_stable_endpoint":classes["SAME_STABLE_ENDPOINT"],
        "different_stable_endpoint":classes["DIFFERENT_STABLE_ENDPOINT"],
        "v4_conservative_stops_before_v2_terminal":classes["V4_CONSERVATIVE_STOP_BEFORE_V2_TERMINAL"],
        "step_delta":{"min":min(deltas),"max":max(deltas),"sum":sum(deltas),
                      "mean":sum(deltas)/len(deltas)}}
    with (out/"v2_v4_chain_comparison.csv").open("w",encoding="utf-8",newline="") as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0].keys()));w.writeheader();w.writerows(rows)
    (out/"v2_v4_chain_comparison_report.json").write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(json.dumps(report,ensure_ascii=False,indent=2))

if __name__=="__main__":
    main()
