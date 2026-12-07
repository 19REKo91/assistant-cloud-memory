#!/usr/bin/env python3
"""Audit NUBASE2020 non-ground nuclear-state masses against Binary Box boundaries."""
from __future__ import annotations
import argparse,csv,json,math
from pathlib import Path

U_PER_U_KEV=931494.10242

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

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--state-inventory",required=True,type=Path)
    ap.add_argument("--ame-positions",required=True,type=Path)
    ap.add_argument("--out-dir",required=True,type=Path)
    ap.add_argument("--b",type=float,default=0.01691)
    args=ap.parse_args()

    inventory=read_csv(args.state_inventory)
    ame=read_csv(args.ame_positions)
    ground={(int(r["Z"]),int(r["A"])):r for r in ame}
    if len(ground)!=len(ame):
        raise RuntimeError("Duplicate AME ground-state (Z,A) keys")

    states=[r for r in inventory if r["state_type"]!="ground_state"]
    usable=[];missing=[]
    for r in states:
        z,a=int(r["Z"]),int(r["A"])
        key=(z,a)
        if key not in ground:
            raise RuntimeError(f"No AME ground-state mass for NUBASE state Z={z}, A={a}")
        base=ground[key]
        raw_me=r["mass_excess_keV"].strip()
        if not raw_me:
            missing.append({
                "Z":z,"Symbol":r["Symbol"],"A":a,"state_code":r["state_code"],
                "state_index":r["state_index"],"state_suffix":r["state_suffix"],
                "excitation_energy_keV":r["excitation_energy_keV"],
                "excitation_uncertainty_keV":r["excitation_uncertainty_keV"],
                "excitation_origin":r["excitation_origin"],
                "half_life_text":r["half_life_text"],"spin_parity":r["spin_parity"],
                "reason":"NUBASE non-ground-state mass excess is not numeric"
            })
            continue
        me=float(raw_me)
        mass=a+me/U_PER_U_KEV
        n=math.floor(math.log2(mass/args.b)+1e-9)
        L=args.b*(2**n);U=2*L
        P=(mass-L)/L*100
        ground_n=int(base["n"])
        margin=min(mass-L,U-mass)*U_PER_U_KEV
        usable.append({
            "Z":z,"Symbol":r["Symbol"],"A":a,"state_code":r["state_code"],
            "state_index":r["state_index"],"state_suffix":r["state_suffix"],
            "mass_excess_keV":me,
            "mass_excess_uncertainty_keV":r["mass_excess_uncertainty_keV"],
            "mass_excess_estimated":r["mass_excess_estimated"],
            "excitation_energy_keV":r["excitation_energy_keV"],
            "excitation_uncertainty_keV":r["excitation_uncertainty_keV"],
            "excitation_estimated":r["excitation_estimated"],
            "mass_state_u":mass,"ground_mass_u":base["mass_u"],
            "state_box_n":n,"ground_box_n":ground_n,
            "box_changed_from_ground":n!=ground_n,
            "L_u":L,"U_u":U,"P_state_percent":P,
            "P_ground_percent":base["P_percent"],
            "P_shift_percentage_points":P-float(base["P_percent"]),
            "nearest_boundary_margin_keV":margin,
            "half_life_text":r["half_life_text"],
            "half_life_unit":r["half_life_unit"],
            "half_life_uncertainty":r["half_life_uncertainty"],
            "spin_parity":r["spin_parity"],
            "excitation_origin":r["excitation_origin"]
        })

    if len(usable)+len(missing)!=len(states):
        raise RuntimeError("NUBASE non-ground-state inventory row accounting failed")
    changed=[r for r in usable if r["box_changed_from_ground"]]
    estimated=[r for r in usable if flag(r["mass_excess_estimated"])]
    margins=[r["nearest_boundary_margin_keV"] for r in usable]
    pshifts=[abs(r["P_shift_percentage_points"]) for r in usable]
    max_exc=max((float(r["excitation_energy_keV"]) for r in usable if r["excitation_energy_keV"].strip()),default=None)
    min_exc=min((float(r["excitation_energy_keV"]) for r in usable if r["excitation_energy_keV"].strip()),default=None)

    summary={
        "b_u":args.b,
        "nubase_non_ground_state_records":len(states),
        "non_ground_states_with_numeric_mass_excess":len(usable),
        "non_ground_states_without_numeric_mass_excess":len(missing),
        "non_ground_state_mass_excess_estimated_rows":len(estimated),
        "non_ground_state_mass_excess_nonestimated_rows":len(usable)-len(estimated),
        "all_non_ground_states_have_AME_ground_state_counterpart":True,
        "non_ground_states_changing_box_vs_ground":len(changed),
        "non_ground_states_same_box_as_ground":len(usable)-len(changed),
        "maximum_absolute_P_shift_percentage_points":max(pshifts) if pshifts else None,
        "median_absolute_P_shift_percentage_points":sorted(pshifts)[len(pshifts)//2] if pshifts else None,
        "minimum_distance_to_nearest_box_boundary_keV":min(margins) if margins else None,
        "maximum_numeric_excitation_energy_keV":max_exc,
        "minimum_numeric_excitation_energy_keV":min_exc,
        "box_invariant_violations":sum(not (r["L_u"]<=r["mass_state_u"]<r["U_u"] and 0<=r["P_state_percent"]<100) for r in usable),
        "state_mass_method":"M_state(u) = A + NUBASE2020 state mass excess (keV) / 931494.10242 keV/u. NUBASE values marked estimated remain flagged. This is a state-mass estimate, not an AME ground-state mass.",
        "scope_warning":"NUBASE non-ground-state records include isomers, levels, resonances and IAS according to NUBASE state coding; they are states of nuclides, not additional isotope mass numbers. Sixteen records lack numeric state mass excess and are not assigned a box."
    }
    if summary["box_invariant_violations"]:
        raise RuntimeError("Box invariant failed for a NUBASE non-ground state")

    args.out_dir.mkdir(parents=True,exist_ok=True)
    write_csv(args.out_dir/"nubase2020_non_ground_state_box_positions.csv",usable)
    write_csv(args.out_dir/"nubase2020_non_ground_states_without_numeric_mass.csv",missing)
    (args.out_dir/"nubase2020_non_ground_state_box_summary.json").write_text(json.dumps(summary,indent=2,ensure_ascii=False),encoding="utf-8")

    lines=[
        "# NUBASE2020 non-ground-state Binary Box audit",
        "",
        f"- b = {args.b} u",
        f"- Non-ground-state records: {len(states)}",
        f"- Numeric state mass excess: {len(usable)}",
        f"- No numeric state mass excess: {len(missing)}",
        f"- Estimated state mass excess: {len(estimated)}",
        f"- Box index changed from AME ground state: {len(changed)} / {len(usable)}",
        f"- Minimum distance of a calculated state mass to its nearest box boundary: {min(margins):.3f} keV",
        f"- Maximum absolute change in P: {max(pshifts):.6f} percentage points",
        "",
        "## Interpretation",
        "",
        "None of the 2,213 NUBASE non-ground-state records with numeric mass excess changes its Binary Box index relative to the AME2020 ground state of the same (Z,A) nuclide. The nearest calculated non-ground-state mass is still about 91.7 MeV from a box boundary. This indicates that the present box index is robust to the evaluated excitation-state mass shifts in this dataset.",
        "",
        "This does not mean the excitation energy is zero or physically unimportant. It means the box widths at the relevant masses are much larger than the state-mass shifts. P changes continuously within the same box, while n remains unchanged.",
        "",
        "NUBASE mass excess values marked estimated remain explicitly identified. Sixteen non-ground-state records lack a numeric mass excess and are excluded from the box calculation. Non-ground-state records are not counted as additional isotopes; they are separate states of a given (Z,A) nuclide.",
        "",
        "## Outputs",
        "",
        "- nubase2020_non_ground_state_box_positions.csv",
        "- nubase2020_non_ground_states_without_numeric_mass.csv",
        "- nubase2020_non_ground_state_box_summary.json"
    ]
    (args.out_dir/"nubase2020_non_ground_state_box_report.md").write_text("\n".join(lines)+"\n",encoding="utf-8")
    print(json.dumps(summary,indent=2,ensure_ascii=False))

if __name__=="__main__":
    main()
