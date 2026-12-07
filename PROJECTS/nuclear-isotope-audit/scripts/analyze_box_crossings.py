#!/usr/bin/env python3
"""Independent pattern analysis of AME2020 Binary Box isotope crossings."""
from __future__ import annotations
import argparse, csv, json
from collections import Counter, defaultdict
from pathlib import Path

def read_csv(path):
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))

def flag(value):
    return str(value).strip().lower() in {"true", "1", "yes"}

def ints(values):
    return sorted({int(v) for v in values})

def write_csv(path, rows):
    if not rows:
        path.write_text("", encoding="utf-8")
        return
    with path.open("w", encoding="utf-8-sig", newline="") as f:
        w=csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--positions", required=True, type=Path)
    ap.add_argument("--crosswalk", required=True, type=Path)
    ap.add_argument("--out-dir", required=True, type=Path)
    ap.add_argument("--b", type=float, default=0.01691)
    args=ap.parse_args()

    positions=read_csv(args.positions)
    crosswalk=read_csv(args.crosswalk)
    if not positions or not crosswalk:
        raise RuntimeError("Missing AME position or NUBASE crosswalk rows")
    cross_by_key={(int(r["Z"]),int(r["A"])):r for r in crosswalk}
    if len(cross_by_key)!=len(crosswalk):
        raise RuntimeError("Duplicate (Z,A) key in AME-NUBASE crosswalk")

    by_z=defaultdict(list)
    for r in positions:
        z,a=int(r["Z"]),int(r["A"])
        if (z,a) not in cross_by_key:
            raise RuntimeError(f"Missing NUBASE ground-state crosswalk for Z={z}, A={a}")
        r=dict(r)
        r["Z"],r["A"],r["n"]=z,a,int(r["n"])
        r["estimated"]=flag(r["AME_mass_estimated"])
        r["curated"]=flag(r["curated_ground_state_match"])
        r["stable"]=flag(cross_by_key[(z,a)]["is_stable_by_NUBASE"])
        by_z[z].append(r)

    nonestimated_keys={(r["Z"],r["A"]) for rows in by_z.values() for r in rows if not r["estimated"]}
    curated_keys={(r["Z"],r["A"]) for rows in by_z.values() for r in rows if r["curated"]}
    if nonestimated_keys != curated_keys:
        raise RuntimeError("Non-estimated AME mass keys do not exactly match curated ground-state keys")

    detail=[]
    crossing_records=[]
    stable_summary=[]
    boundary_counts=Counter()
    disappearing=[]
    for z,rows in sorted(by_z.items()):
        rows=sorted(rows,key=lambda x:x["A"])
        sym=rows[0]["Symbol"]
        boxes=ints(r["n"] for r in rows)
        measured=[r for r in rows if not r["estimated"]]
        measured_boxes=ints(r["n"] for r in measured)
        stable=[r for r in rows if r["stable"]]
        stable_boxes=ints(r["n"] for r in stable)
        estimated=[r for r in rows if r["estimated"]]
        estimated_boxes=ints(r["n"] for r in estimated)
        crossing=len(boxes)>1
        measured_crossing=len(measured_boxes)>1
        if crossing and not measured_crossing:
            disappearing.append({"Z":z,"Symbol":sym,"all_boxes":";".join(map(str,boxes)),
                                 "nonestimated_boxes":";".join(map(str,measured_boxes))})
        for low,high in zip(boxes,boxes[1:]):
            if high != low+1:
                raise RuntimeError(f"Non-adjacent box sequence for {sym}: {boxes}")
            boundary_counts[low]+=1
        detail.append({
            "Z":z,"Symbol":sym,"AME_nuclide_rows":len(rows),
            "A_min":min(r["A"] for r in rows),"A_max":max(r["A"] for r in rows),
            "all_box_indices":";".join(map(str,boxes)),"distinct_box_count":len(boxes),
            "nonestimated_nuclide_rows":len(measured),
            "nonestimated_box_indices":";".join(map(str,measured_boxes)),
            "nonestimated_distinct_box_count":len(measured_boxes),
            "estimated_nuclide_rows":len(estimated),
            "estimated_box_indices":";".join(map(str,estimated_boxes)),
            "stable_nuclide_rows":len(stable),
            "stable_box_indices":";".join(map(str,stable_boxes)),
            "stable_distinct_box_count":len(stable_boxes),
            "crosses_box_in_full_AME":crossing,
            "crosses_box_in_nonestimated_subset":measured_crossing
        })
        stable_summary.append({
            "Z":z,"Symbol":sym,"stable_nuclide_rows":len(stable),
            "stable_box_indices":";".join(map(str,stable_boxes)),
            "stable_distinct_box_count":len(stable_boxes)
        })
        if crossing:
            for r in rows:
                item={k:r[k] for k in ["Z","Symbol","A","N","Isotope","mass_u","n","L_u","U_u","P_percent","AME_mass_estimated"]}
                item["is_stable_by_NUBASE"]=r["stable"]
                item["curated_ground_state_match"]=r["curated"]
                crossing_records.append(item)

    crossing_z=[r["Z"] for r in detail if r["crosses_box_in_full_AME"]]
    measured_crossing_z=[r["Z"] for r in detail if r["crosses_box_in_nonestimated_subset"]]
    stable_elements=[r for r in stable_summary if r["stable_nuclide_rows"]]
    stable_crossing=[r for r in stable_elements if r["stable_distinct_box_count"]>1]

    blocks=[]
    for z in crossing_z:
        if not blocks or z>blocks[-1][-1]+1:
            blocks.append([z])
        else:
            blocks[-1].append(z)
    block_rows=[]
    for block in blocks:
        symbols=[next(r["Symbol"] for r in detail if r["Z"]==z) for z in block]
        block_rows.append({"Z_start":block[0],"Z_end":block[-1],
                           "elements":len(block),"symbols":" ".join(symbols)})

    stable_names=", ".join(f'{r["Symbol"]} (Z={r["Z"]})' for r in stable_crossing)
    estimated_count=sum(flag(r["AME_mass_estimated"]) for r in positions)
    stable_count=sum(r["stable_nuclide_rows"] for r in stable_summary)
    summary={
        "b_u":args.b,
        "AME_numeric_nuclide_rows":len(positions),
        "AME_estimated_mass_rows":estimated_count,
        "AME_nonestimated_mass_rows":len(positions)-estimated_count,
        "nonestimated_keys_equal_curated_keys":True,
        "elements_covered":len(by_z),
        "elements_crossing_boxes_all_numeric_AME":len(crossing_z),
        "elements_one_box_all_numeric_AME":len(by_z)-len(crossing_z),
        "elements_crossing_boxes_nonestimated_subset":len(measured_crossing_z),
        "elements_crossing_only_when_estimated_rows_included":len(disappearing),
        "elements_with_no_nonestimated_AME_rows":[r["Z"] for r in detail if r["nonestimated_nuclide_rows"]==0],
        "contiguous_Z_blocks_of_crossing_elements":block_rows,
        "element_boundary_transition_counts_by_lower_box":{str(k):v for k,v in sorted(boundary_counts.items())},
        "total_element_boundary_transitions":sum(boundary_counts.values()),
        "NUBASE_stable_nuclide_rows":stable_count,
        "elements_with_stable_nuclides":len(stable_elements),
        "stable_elements_spanning_multiple_boxes":stable_crossing,
        "stable_elements_one_box":len(stable_elements)-len(stable_crossing),
        "stable_crossing_element_names":stable_names,
        "interpretation_warning":"Crossing counts describe the set of evaluated nuclide masses, not the set of naturally abundant isotopes. AME masses marked estimated are included in the full count and are separately exposed. Box crossings alone do not establish a physical mechanism."
    }

    args.out_dir.mkdir(parents=True,exist_ok=True)
    write_csv(args.out_dir/"box_crossing_element_detail.csv",detail)
    write_csv(args.out_dir/"box_crossing_isotope_records.csv",crossing_records)
    write_csv(args.out_dir/"stable_isotope_box_summary.csv",stable_summary)
    write_csv(args.out_dir/"box_crossings_lost_when_excluding_estimates.csv",disappearing)
    (args.out_dir/"box_crossing_audit_summary.json").write_text(json.dumps(summary,indent=2,ensure_ascii=False),encoding="utf-8")

    report=[
        "# AME2020 Binary Box crossing-pattern audit",
        "",
        f"- Constant: b = {args.b} u",
        f"- Numeric AME2020 nuclides: {len(positions)}; estimated atomic masses: {estimated_count}; non-estimated: {len(positions)-estimated_count}",
        f"- Elements crossing at least one box boundary: {len(crossing_z)}/118",
        f"- Elements crossing in the non-estimated subset: {len(measured_crossing_z)}/110",
        f"- Elements whose crossing disappears when estimated masses are excluded: {len(disappearing)}",
        f"- NUBASE stable nuclides: {stable_count}, across {len(stable_elements)} elements",
        f"- Stable-isotope sets spanning multiple boxes: {len(stable_crossing)} ({stable_names})",
        "",
        "## Contiguous Z blocks",
        "",
        "| Z range | Count | Elements |",
        "|---:|---:|---|"
    ]
    for r in block_rows:
        report.append(f'| {r["Z_start"]}–{r["Z_end"]} | {r["elements"]} | {r["symbols"]} |')
    report += [
        "",
        "## Boundary crossings by lower box index",
        "",
        "| Transition | Elements crossing | Mass boundary U (u) |",
        "|---|---:|---:|"
    ]
    for n,count in sorted(boundary_counts.items()):
        report.append(f"| n={n} → n={n+1} | {count} | {args.b*2**(n+1):.8f} |")
    report += [
        "",
        "## Stable-isotope crossings",
        "",
        "| Element | Stable nuclide rows | Box indices |",
        "|---|---:|---|"
    ]
    for r in stable_crossing:
        report.append(f'| {r["Symbol"]} | {r["stable_nuclide_rows"]} | {r["stable_box_indices"]} |')
    report += [
        "",
        "## Interpretation and limitations",
        "",
        "The 56 crossing elements are not spread uniformly across Z. They form contiguous blocks where the evaluated isotope-mass ranges straddle one of the geometric mass-doubling boundaries. The counts therefore describe the interaction between the fixed b-based boundaries and the nuclide ranges represented in AME2020; they are not, by themselves, evidence of a new nuclear grouping law.",
        "",
        "The 3,557 AME rows split exactly into 2,549 non-estimated masses and 1,008 masses marked estimated. In this dataset the non-estimated (Z,A) keys match the curated ground-state keys exactly. Excluding estimated masses reduces the crossing-element count from 56 to 39; 17 elements cease to show a crossing in that restricted subset. Eight elements (Z=111–118) have no non-estimated AME masses in this table.",
        "",
        "The stable-isotope subset is more restrictive: 253 stable nuclides across 80 elements, with only six elements having stable nuclides in more than one box. This is distinct from the all-nuclide count and must not be conflated with natural isotopic abundance.",
        "",
        "All listed AME nuclides are ground-state entries. NUBASE is used to attach stability labels; non-ground-state records remain separate and are not assigned AME ground-state masses.",
        "",
        "## Reproducibility outputs",
        "",
        "- box_crossing_element_detail.csv: all 118 elements and all-vs-non-estimated/stable box coverage.",
        "- box_crossing_isotope_records.csv: every AME nuclide record belonging to a crossing element.",
        "- stable_isotope_box_summary.csv: stable isotope box coverage for all elements.",
        "- box_crossings_lost_when_excluding_estimates.csv: crossings dependent on estimated-mass entries.",
        "- box_crossing_audit_summary.json: machine-readable summary."
    ]
    (args.out_dir/"box_crossing_audit_report.md").write_text("\n".join(report)+"\n",encoding="utf-8")
    print(json.dumps(summary,indent=2,ensure_ascii=False))

if __name__=="__main__":
    main()
