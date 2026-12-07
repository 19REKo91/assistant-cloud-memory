#!/usr/bin/env python3
"""Crosswalk the full NUBASE2020 state inventory to AME2020 ground-state masses."""
from __future__ import annotations
import argparse, csv, hashlib, json, re, shutil
from collections import Counter, defaultdict
from pathlib import Path

def optional_number(value):
    value = value.strip()
    if not value or "*" in value:
        return None
    try:
        return float(value.replace("#", "."))
    except ValueError:
        return None

def parse_nubase(path):
    states=[]
    for line_no, raw in enumerate(path.read_text(encoding="ascii", errors="replace").splitlines(), 1):
        if not raw.strip() or raw.startswith("#") or len(raw) < 118:
            continue
        try:
            a=int(raw[0:3])
            state_code=raw[4:8]
            z=int(state_code[:3])
            state_index=int(state_code[3])
        except (ValueError, IndexError):
            continue
        if not (1 <= z <= 118 and a >= z):
            continue
        symbol_match=re.search(r"[A-Z][a-z]?", raw[11:16])
        symbol=symbol_match.group(0) if symbol_match else ""
        states.append({
            "Z":z,"A":a,"Symbol":symbol,"state_code":state_code,
            "state_index":state_index,"state_suffix":raw[16:17].strip(),
            "is_ground_state":state_index==0,
            "mass_excess_keV":optional_number(raw[18:31]),
            "mass_excess_uncertainty_keV":optional_number(raw[31:42]),
            "mass_excess_estimated":"#" in raw[18:31],
            "excitation_energy_keV":optional_number(raw[42:54]),
            "excitation_uncertainty_keV":optional_number(raw[54:65]),
            "excitation_estimated":"#" in raw[42:54],
            "excitation_origin":raw[65:67].strip(),
            "isomer_order_uncertain":raw[67:68].strip(),
            "isomer_order_reversed":raw[68:69].strip(),
            "half_life_text":raw[69:78].strip(),
            "half_life_unit":raw[78:80].strip(),
            "half_life_uncertainty":raw[81:88].strip(),
            "half_life_estimated":"#" in raw[69:78],
            "spin_parity":raw[88:102].strip(),
            "ensdf_year":raw[102:104].strip(),
            "discovery_year":raw[114:118].strip(),
            "decay_modes":raw[119:209].strip() if len(raw)>=209 else raw[119:].strip(),
            "source_line":line_no,"raw_line":raw
        })
    return states

def write_csv(path, rows):
    if not rows:
        path.write_text("", encoding="utf-8")
        return
    with path.open("w",encoding="utf-8-sig",newline="") as stream:
        writer=csv.DictWriter(stream,fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--nubase-file",required=True,type=Path)
    parser.add_argument("--ame-csv",required=True,type=Path)
    parser.add_argument("--out-dir",required=True,type=Path)
    args=parser.parse_args()

    states=parse_nubase(args.nubase_file)
    if not states:
        raise RuntimeError("No NUBASE2020 state records parsed")
    by_key=defaultdict(list)
    ground={}
    duplicate_ground=[]
    for state in states:
        key=(state["Z"],state["A"])
        by_key[key].append(state)
        if state["is_ground_state"]:
            if key in ground:
                duplicate_ground.append({"Z":key[0],"A":key[1]})
            else:
                ground[key]=state

    with args.ame_csv.open(encoding="utf-8-sig",newline="") as stream:
        ame_rows=list(csv.DictReader(stream))
    if not ame_rows:
        raise RuntimeError("AME isotope-position CSV is empty")
    ame_keys={(int(x["Z"]),int(x["A"])) for x in ame_rows}

    crosswalk=[]
    missing_ame=[]
    stable_by_z=defaultdict(list)
    for row in ame_rows:
        key=(int(row["Z"]),int(row["A"]))
        gs=ground.get(key)
        all_states=by_key.get(key,[])
        state_count=len(all_states)
        non_ground=[x for x in all_states if not x["is_ground_state"]]
        stable=bool(gs and gs["half_life_text"].strip().lower()=="stbl")
        if stable:
            stable_by_z[key[0]].append(row)
        item={
            "Z":key[0],"Symbol":row["Symbol"],"A":key[1],"Isotope":row["Isotope"],
            "mass_u":row["mass_u"],"n":row["n"],"P_percent":row["P_percent"],
            "NUBASE_ground_state_match":bool(gs),
            "NUBASE_half_life_text":gs["half_life_text"] if gs else "",
            "NUBASE_half_life_unit":gs["half_life_unit"] if gs else "",
            "NUBASE_half_life_uncertainty":gs["half_life_uncertainty"] if gs else "",
            "NUBASE_half_life_estimated":gs["half_life_estimated"] if gs else "",
            "NUBASE_mass_excess_keV":gs["mass_excess_keV"] if gs else "",
            "NUBASE_mass_excess_uncertainty_keV":gs["mass_excess_uncertainty_keV"] if gs else "",
            "NUBASE_mass_excess_estimated":gs["mass_excess_estimated"] if gs else "",
            "NUBASE_spin_parity":gs["spin_parity"] if gs else "",
            "NUBASE_discovery_year":gs["discovery_year"] if gs else "",
            "NUBASE_decay_modes":gs["decay_modes"] if gs else "",
            "NUBASE_state_records_for_nuclide":state_count,
            "NUBASE_non_ground_state_records_for_nuclide":len(non_ground),
            "NUBASE_non_ground_state_indices":";".join(str(x["state_code"]) for x in non_ground),
            "is_stable_by_NUBASE":stable,
            "AME_source_line":row["source_line"]
        }
        crosswalk.append(item)
        if not gs:
            missing_ame.append({
                "Z":key[0],"Symbol":row["Symbol"],"A":key[1],
                "AME_source_line":row["source_line"]
            })

    ground_not_ame=[]
    for key,state in sorted(ground.items()):
        if key not in ame_keys:
            ground_not_ame.append({
                "Z":state["Z"],"Symbol":state["Symbol"],"A":state["A"],
                "NUBASE_state_code":state["state_code"],
                "NUBASE_mass_excess_keV":state["mass_excess_keV"],
                "NUBASE_half_life_text":state["half_life_text"],
                "NUBASE_source_line":state["source_line"]
            })

    stable_multi=[]
    for z,arr in sorted(stable_by_z.items()):
        boxes=sorted({int(x["n"]) for x in arr})
        if len(boxes)>1:
            stable_multi.append({
                "Z":z,"Symbol":arr[0]["Symbol"],
                "stable_ground_state_nuclides":len(arr),"box_n_values":boxes
            })

    state_inventory=[]
    for x in states:
        state_inventory.append({
            "Z":x["Z"],"Symbol":x["Symbol"],"A":x["A"],
            "state_code":x["state_code"],"state_index":x["state_index"],
            "state_suffix":x["state_suffix"],
            "state_type":"ground_state" if x["is_ground_state"] else "non_ground_state",
            "mass_excess_keV":x["mass_excess_keV"],
            "mass_excess_uncertainty_keV":x["mass_excess_uncertainty_keV"],
            "mass_excess_estimated":x["mass_excess_estimated"],
            "excitation_energy_keV":x["excitation_energy_keV"],
            "excitation_uncertainty_keV":x["excitation_uncertainty_keV"],
            "excitation_estimated":x["excitation_estimated"],
            "excitation_origin":x["excitation_origin"],
            "half_life_text":x["half_life_text"],
            "half_life_unit":x["half_life_unit"],
            "half_life_uncertainty":x["half_life_uncertainty"],
            "half_life_estimated":x["half_life_estimated"],
            "spin_parity":x["spin_parity"],
            "discovery_year":x["discovery_year"],
            "decay_modes":x["decay_modes"],
            "source_line":x["source_line"]
        })

    args.out_dir.mkdir(parents=True,exist_ok=True)
    write_csv(args.out_dir/"ame2020_nubase2020_ground_state_crosswalk.csv",crosswalk)
    write_csv(args.out_dir/"nubase2020_state_inventory.csv",state_inventory)
    write_csv(args.out_dir/"ame2020_rows_without_nubase_ground_state.csv",missing_ame)
    write_csv(args.out_dir/"nubase2020_ground_states_without_ame_mass.csv",ground_not_ame)
    write_csv(args.out_dir/"nubase2020_duplicate_ground_state_keys.csv",duplicate_ground)
    shutil.copy2(args.nubase_file,args.out_dir/"nubase_4.mas20.txt")

    ground_rows=[x for x in states if x["is_ground_state"]]
    non_ground_rows=[x for x in states if not x["is_ground_state"]]
    summary={
        "source":"NUBASE2020 nubase_4.mas20 from IAEA Atomic Mass Data Center",
        "source_file":args.nubase_file.name,
        "source_sha256":hashlib.sha256(args.nubase_file.read_bytes()).hexdigest(),
        "source_total_lines":sum(1 for _ in args.nubase_file.open(encoding="ascii",errors="replace")),
        "nubase_state_records_Z1_to118":len(states),
        "nubase_ground_state_records":len(ground_rows),
        "nubase_non_ground_state_records":len(non_ground_rows),
        "nubase_ground_state_unique_Z_A_keys":len(ground),
        "duplicate_nubase_ground_state_keys":duplicate_ground,
        "ame2020_numeric_mass_rows_crosswalked":len(ame_rows),
        "ame_rows_with_nubase_ground_state_match":len(ame_rows)-len(missing_ame),
        "ame_rows_without_nubase_ground_state":len(missing_ame),
        "nubase_ground_states_without_ame_numeric_mass":len(ground_not_ame),
        "stable_ame_nuclides_with_nubase_ground_state":sum(x["is_stable_by_NUBASE"] for x in crosswalk),
        "stable_elements_with_nubase_ground_state":len(stable_by_z),
        "stable_elements_spanning_multiple_boxes":stable_multi,
        "total_nubase_isomer_and_excited_state_records":len(non_ground_rows),
        "scope_note":"NUBASE state records are kept separate from AME ground-state atomic masses. Non-ground-state records include isomers, levels, resonances and IAS according to NUBASE state coding; they are not assigned an AME ground-state atomic mass."
    }
    (args.out_dir/"nubase2020_crosswalk_summary.json").write_text(
        json.dumps(summary,indent=2,ensure_ascii=False),encoding="utf-8")
    print(json.dumps(summary,indent=2,ensure_ascii=False))

if __name__=="__main__":
    main()
