#!/usr/bin/env python3
"""All-isotope Binary Box sensitivity audit for v6.2."""
from __future__ import annotations
import csv, json, math, re
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
V62 = ROOT / "PROJECTS/element-mass-doubling/binary_box_model_v6_2.py"
ISOTOPES = ROOT / "PROJECTS/nuclear-isotope-audit/outputs/isotope_cumulative_steps_clean.csv"
OUT = ROOT / "PROJECTS/nuclear-isotope-audit/outputs/all_isotopes_box_audit"
B = 0.01691

def load_selected():
    source = V62.read_text(encoding="utf-8")
    m = re.search(r"DATA_JSON\s*=\s*r'''([\s\S]*?)'''", source)
    if not m: raise RuntimeError("DATA_JSON not found in v6.2 source")
    return {int(x["Z"]): x for x in json.loads(m.group(1))}

def read_isotopes():
    rows=[]
    with ISOTOPES.open(encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            if r.get("AME_match","").strip().lower()!="true": continue
            if r.get("Ground_state_candidate","").strip().lower()!="true": continue
            try:
                z,a=int(r["Z"]),int(r["A"]); mass=float(r["AME_atomic_mass_u"])
            except (KeyError,TypeError,ValueError): continue
            if not math.isfinite(mass) or mass<=0: continue
            rows.append({"Z":z,"A":a,"N":int(r["N"]),"Symbol":r["Symbol"],
                "mass_u":mass,"Isotope":f'{r["Symbol"]}-{a}',
                "AME_estimated":r.get("AME_atomic_mass_estimated",""),
                "Quality_class":r.get("Quality_class",""),
                "AME_source_line":r.get("AME_source_line",""),
                "NUBASE_source_line":r.get("NUBASE_source_line",""),
                "Half_life_text":r.get("Half_life_text","")})
    return rows

def box(mass):
    n=math.floor(math.log2(mass/B)); low=B*(2**n); high=2*low
    return n,low,high,100*(mass-low)/low

def write_csv(path, rows):
    if not rows: return
    with path.open("w",encoding="utf-8-sig",newline="") as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)

def main():
    selected=load_selected(); isotopes=read_isotopes()
    if not isotopes: raise RuntimeError("No matched ground-state isotope rows")
    grouped=defaultdict(list)
    for x in isotopes:
        x["n"],x["L_u"],x["U_u"],x["P_percent"]=box(x["mass_u"])
        grouped[x["Z"]].append(x)

    ordered_z=sorted(selected); ref_cz={}; gap=mass_sum=0.0
    for z in ordered_z:
        s=selected[z]; _,_,u,_=box(float(s["M"]))
        gap+=u-float(s["M"]); mass_sum+=float(s["M"])
        ref_cz[z]=100*gap/mass_sum

    isotope_rows=[]; element_rows=[]; impact_rows=[]
    for z in sorted(grouped):
        arr=sorted(grouped[z],key=lambda x:(x["A"],x["N"]))
        s=selected.get(z); selected_a=int(s["A"]) if s else None
        selected_mass=float(s["M"]) if s else None
        selected_n=box(selected_mass)[0] if s else None
        selected_found=any(x["A"]==selected_a for x in arr) if s else False
        ns=sorted({x["n"] for x in arr})
        for x in arr:
            row=dict(x)
            row["v6_2_selected_isotope"]=s["Isotope"] if s else ""
            row["is_v6_2_selected_isotope_A"]=(x["A"]==selected_a) if s else False
            row["delta_P_vs_v6_2_selected_percentage_points"]=(x["P_percent"]-box(selected_mass)[3]) if s else ""
            row["delta_n_vs_v6_2_selected"]=(x["n"]-selected_n) if s else ""
            isotope_rows.append(row)
            if s:
                alt_gap=alt_mass_sum=0.0
                for zz in ordered_z:
                    ss=selected[zz]
                    mm=x["mass_u"] if zz==z else float(ss["M"])
                    _,_,uu,_=box(mm)
                    alt_gap+=uu-mm; alt_mass_sum+=mm
                    alt_cz=100*alt_gap/alt_mass_sum
                    impact_rows.append({
                        "changed_element_Z":z,"changed_isotope":x["Isotope"],
                        "evaluated_element_Z":zz,"reference_C_Z_percent":ref_cz[zz],
                        "alternate_C_Z_percent":alt_cz,
                        "delta_C_Z_percentage_points":alt_cz-ref_cz[zz],
                        "is_downstream_or_same":zz>=z})

        element_rows.append({
            "Z":z,"Symbol":arr[0]["Symbol"],"isotope_count_in_input":len(arr),
            "A_min":min(x["A"] for x in arr),"A_max":max(x["A"] for x in arr),
            "distinct_box_count":len(ns),"box_n_values":";".join(map(str,ns)),
            "n_min":min(ns),"n_max":max(ns),
            "P_min_percent":min(x["P_percent"] for x in arr),
            "P_max_percent":max(x["P_percent"] for x in arr),
            "P_range_percentage_points":max(x["P_percent"] for x in arr)-min(x["P_percent"] for x in arr),
            "v6_2_selected_isotope":s["Isotope"] if s else "",
            "v6_2_selected_A_found_in_input":selected_found,
            "v6_2_selected_n":selected_n if s else "",
            "v6_2_selected_P_percent":box(selected_mass)[3] if s else "",
            "selected_n_is_representative_of_all_isotopes":len(ns)==1 and selected_found})

    OUT.mkdir(parents=True,exist_ok=True)
    write_csv(OUT/"all_isotopes_box_positions.csv",isotope_rows)
    write_csv(OUT/"element_isotope_sensitivity.csv",element_rows)
    write_csv(OUT/"isotope_replacement_CZ_impact.csv",impact_rows)

    covered=sorted(grouped)
    multi=[x for x in element_rows if x["distinct_box_count"]>1]
    stable_multi=[]
    for z in covered:
        arr=grouped[z]
        stable=[x for x in arr if str(x["Half_life_text"]).strip().lower()=="stbl"]
        stable_ns=sorted({x["n"] for x in stable})
        if len(stable_ns)>1:
            stable_multi.append({"Z":z,"Symbol":arr[0]["Symbol"],
                "stable_isotope_count":len(stable),"stable_box_numbers":stable_ns})
    selected_missing=[{"Z":z,"Symbol":s["Symbol"],"Isotope":s["Isotope"],"A":s["A"]}
        for z,s in selected.items()
        if z not in grouped or not any(x["A"]==int(s["A"]) for x in grouped[z])]
    summary={
        "b_u":B,"input_file":str(ISOTOPES.relative_to(ROOT)),
        "v6_2_source":str(V62.relative_to(ROOT)),
        "input_ground_state_AME_matched_rows":len(isotopes),
        "covered_elements":len(covered),"covered_Z_min":min(covered),"covered_Z_max":max(covered),
        "v6_2_elements":len(selected),
        "elements_with_all_isotopes_in_one_box":len(element_rows)-len(multi),
        "elements_with_isotopes_spanning_multiple_boxes":len(multi),
        "multi_box_elements":[{"Z":x["Z"],"Symbol":x["Symbol"],
            "isotope_count":x["isotope_count_in_input"],"box_n_values":x["box_n_values"],
            "P_min_percent":x["P_min_percent"],"P_max_percent":x["P_max_percent"]} for x in multi],
        "stable_isotope_multi_box_elements":stable_multi,
        "v6_2_selected_isotope_missing_from_input":selected_missing,
        "cumulative_CZ_replacement_scenarios":len(impact_rows),
        "note":"Scope: every matched ground-state row in the committed curated isotope table; not every evaluated AME state or every known nuclide. v6.2 equations and constants are unchanged."}
    (OUT/"summary.json").write_text(json.dumps(summary,indent=2,ensure_ascii=False),encoding="utf-8")
    lines=["# All-isotope Binary Box v6.2 sensitivity audit","",
        f"- b = {B} u (unchanged)",f"- Input records: {len(isotopes)} matched ground-state isotope rows",
        f"- Elements covered: {len(covered)} (Z={min(covered)}–{max(covered)})",
        f"- Elements spanning multiple boxes: {len(multi)}",
        f"- Elements staying in one box: {len(element_rows)-len(multi)}",
        f"- Multi-box cases among stable isotopes: {len(stable_multi)}",
        f"- v6.2 selected isotopes absent from this input: {len(selected_missing)}","",
        "## Multi-box elements","","| Z | Element | Isotopes | Box n values | P min (%) | P max (%) |",
        "|---:|---|---:|---|---:|---:|"]
    for x in multi:
        lines.append(f'| {x["Z"]} | {x["Symbol"]} | {x["isotope_count_in_input"]} | {x["box_n_values"]} | {x["P_min_percent"]:.4f} | {x["P_max_percent"]:.4f} |')
    lines += ["","## Stable-isotope multi-box cases","","| Z | Element | Stable isotopes | Box n values |","|---:|---|---:|---|"]
    for x in stable_multi:
        lines.append(f'| {x["Z"]} | {x["Symbol"]} | {x["stable_isotope_count"]} | {", ".join(map(str,x["stable_box_numbers"]))} |')
    lines += ["","## Interpretation boundary","",
        "This audit measures isotope sensitivity under unchanged v6.2 equations. Each C_Z scenario replaces one selected isotope and recomputes the inherited cumulative sequence downstream. Coverage limitations are explicit in summary.json.","",
        "## Output files","",
        "- all_isotopes_box_positions.csv: every included isotope with n, L, U, P.",
        "- element_isotope_sensitivity.csv: one summary row per covered element.",
        "- isotope_replacement_CZ_impact.csv: downstream C_Z effect for each isotope replacement.",
        "- summary.json: machine-readable summary and coverage limitations."]
    (OUT/"README.md").write_text("\n".join(lines)+"\n",encoding="utf-8")
    print(json.dumps(summary,indent=2,ensure_ascii=False))

if __name__=="__main__": main()
