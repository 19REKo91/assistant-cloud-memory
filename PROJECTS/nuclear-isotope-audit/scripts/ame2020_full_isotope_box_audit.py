#!/usr/bin/env python3
"""Full AME2020 nuclide-table Binary Box audit; does not modify v6.2."""
from __future__ import annotations
import argparse, csv, hashlib, json, math, re, shutil
from collections import Counter, defaultdict
from pathlib import Path

B = 0.01691
ELEMENTS = set("""H He Li Be B C N O F Ne Na Mg Al Si P S Cl Ar K Ca Sc Ti V Cr Mn Fe Co Ni Cu Zn Ga Ge As Se Br Kr Rb Sr Y Zr Nb Mo Tc Ru Rh Pd Ag Cd In Sn Sb Te I Xe Cs Ba La Ce Pr Nd Pm Sm Eu Gd Tb Dy Ho Er Tm Yb Lu Hf Ta W Re Os Ir Pt Au Hg Tl Pb Bi Po At Rn Fr Ra Ac Th Pa U Np Pu Am Cm Bk Cf Es Fm Md No Lr Rf Db Sg Bh Hs Mt Ds Rg Cn Nh Fl Mc Lv Ts Og""".split())

def number(token):
    return float(token.strip().replace("#", "."))

def parse_ame(path):
    rows, excluded = [], []
    data_lines = 0
    for line_no, raw in enumerate(path.read_text(encoding="ascii", errors="replace").splitlines(), 1):
        if not raw.strip():
            continue
        fields = raw[1:].split() if len(raw) > 1 else []
        if len(fields) < 8:
            continue
        try:
            nz, n, z, a = map(int, fields[:4])
        except (ValueError, TypeError):
            continue
        if not (1 <= z <= 118 and a >= z and fields[4] in ELEMENTS):
            continue
        data_lines += 1
        try:
            integer_u = int(fields[-3].replace("#", ""))
            fractional_micro_u = number(fields[-2])
            uncertainty_micro_u = number(fields[-1])
            mass_u = integer_u + fractional_micro_u * 1e-6
            uncertainty_u = uncertainty_micro_u * 1e-6
            if not math.isfinite(mass_u) or mass_u <= 0:
                raise ValueError("invalid atomic mass")
        except (ValueError, IndexError):
            excluded.append({"source_line": line_no, "Z": z, "A": a, "N": n,
                "Symbol": fields[4], "reason": "atomic mass field is not numeric", "raw_line": raw})
            continue
        rows.append({"Z": z, "A": a, "N": n, "Symbol": fields[4], "NZ_field": nz,
            "mass_u": mass_u, "mass_uncertainty_u": uncertainty_u,
            "AME_mass_estimated": ("#" in fields[-3] or "#" in fields[-2]),
            "AME_uncertainty_estimated": "#" in fields[-1],
            "AME_any_field_estimated": "#" in raw,
            "AME_annotation": fields[5] if len(fields) > 5 else "",
            "source_line": line_no, "raw_line": raw})
    return rows, excluded, data_lines

def load_selected(path):
    source = path.read_text(encoding="utf-8")
    match = re.search(r"DATA_JSON\s*=\s*r'''([\s\S]*?)'''", source)
    if not match:
        raise RuntimeError("DATA_JSON not found in v6.2 source")
    return {int(row["Z"]): row for row in json.loads(match.group(1))}

def load_curated(path):
    result = {}
    if not path.exists():
        return result
    with path.open(encoding="utf-8-sig", newline="") as stream:
        for row in csv.DictReader(stream):
            if row.get("AME_match", "").strip().lower() != "true":
                continue
            if row.get("Ground_state_candidate", "").strip().lower() != "true":
                continue
            try:
                key = (int(row["Z"]), int(row["A"]))
                result[key] = {"Half_life_text": row.get("Half_life_text", ""),
                    "Quality_class": row.get("Quality_class", ""),
                    "AME_atomic_mass_estimated": row.get("AME_atomic_mass_estimated", "").strip().lower() == "true",
                    "curated_mass_u": float(row["AME_atomic_mass_u"])}
            except (KeyError, ValueError, TypeError):
                continue
    return result

def box(mass):
    n = math.floor(math.log2(mass / B) + 1e-9)
    low = B * (2 ** n)
    high = 2 * low
    return n, low, high, 100.0 * (mass - low) / low

def write_csv(path, rows):
    if not rows:
        path.write_text("", encoding="utf-8")
        return
    with path.open("w", encoding="utf-8-sig", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--ame-file", required=True, type=Path)
    parser.add_argument("--v62-file", required=True, type=Path)
    parser.add_argument("--curated-file", required=True, type=Path)
    parser.add_argument("--out-dir", required=True, type=Path)
    args = parser.parse_args()

    selected = load_selected(args.v62_file)
    curated = load_curated(args.curated_file)
    ame_rows, excluded, parsed_data_lines = parse_ame(args.ame_file)
    if not ame_rows:
        raise RuntimeError("No numeric AME2020 atomic-mass rows parsed")

    by_z = defaultdict(list)
    key_counts = Counter()
    for row in ame_rows:
        row["n"], row["L_u"], row["U_u"], row["P_percent"] = box(row["mass_u"])
        key = (row["Z"], row["A"])
        key_counts[key] += 1
        c = curated.get(key, {})
        row["curated_ground_state_match"] = bool(c)
        row["NUBASE_half_life_text"] = c.get("Half_life_text", "")
        row["curated_quality_class"] = c.get("Quality_class", "")
        row["curated_mass_difference_u"] = row["mass_u"] - c["curated_mass_u"] if c else ""
        by_z[row["Z"]].append(row)

    duplicate_keys = [{"Z": z, "A": a, "count": count}
        for (z, a), count in sorted(key_counts.items()) if count > 1]
    covered_z = sorted(by_z)
    ordered_z = sorted(selected)

    base_gap = base_mass = 0.0
    reference_cz = {}
    for z in ordered_z:
        mass = float(selected[z]["M"])
        _, _, upper, _ = box(mass)
        base_gap += upper - mass
        base_mass += mass
        reference_cz[z] = 100.0 * base_gap / base_mass

    isotope_output, element_output, selected_output, impact_output = [], [], [], []
    for z in covered_z:
        arr = sorted(by_z[z], key=lambda x: (x["A"], x["source_line"]))
        ns = sorted({x["n"] for x in arr})
        for row in arr:
            isotope_output.append({
                "Z": row["Z"], "Symbol": row["Symbol"], "A": row["A"], "N": row["N"],
                "Isotope": f'{row["Symbol"]}-{row["A"]}', "mass_u": row["mass_u"],
                "mass_uncertainty_u": row["mass_uncertainty_u"],
                "AME_mass_estimated": row["AME_mass_estimated"],
                "AME_uncertainty_estimated": row["AME_uncertainty_estimated"],
                "AME_any_field_estimated": row["AME_any_field_estimated"], "n": row["n"],
                "L_u": row["L_u"], "U_u": row["U_u"], "P_percent": row["P_percent"],
                "curated_ground_state_match": row["curated_ground_state_match"],
                "NUBASE_half_life_text": row["NUBASE_half_life_text"],
                "curated_quality_class": row["curated_quality_class"],
                "curated_AME_atomic_mass_estimated": curated.get((row["Z"], row["A"]), {}).get("AME_atomic_mass_estimated", ""),
                "curated_mass_estimate_flag_matches": (row["AME_mass_estimated"] == curated[(row["Z"], row["A"])]["AME_atomic_mass_estimated"]) if (row["Z"], row["A"]) in curated else "",
                "curated_mass_difference_u": row["curated_mass_difference_u"],
                "source_line": row["source_line"]})
            gap = mass_sum = 0.0
            for zz in ordered_z:
                original = float(selected[zz]["M"])
                mass = row["mass_u"] if zz == z else original
                _, _, upper, _ = box(mass)
                gap += upper - mass
                mass_sum += mass
                alternate_cz = 100.0 * gap / mass_sum
                impact_output.append({
                    "changed_element_Z": z, "changed_isotope": f'{row["Symbol"]}-{row["A"]}',
                    "evaluated_element_Z": zz, "reference_C_Z_percent": reference_cz[zz],
                    "alternate_C_Z_percent": alternate_cz,
                    "delta_C_Z_percentage_points": alternate_cz - reference_cz[zz],
                    "is_downstream_or_same": zz >= z})

        element_output.append({
            "Z": z, "Symbol": arr[0]["Symbol"], "AME_nuclide_rows": len(arr),
            "A_min": min(x["A"] for x in arr), "A_max": max(x["A"] for x in arr),
            "estimated_mass_rows": sum(bool(x["AME_mass_estimated"]) for x in arr),
            "distinct_box_count": len(ns), "box_n_values": ";".join(map(str, ns)),
            "n_min": min(ns), "n_max": max(ns),
            "P_min_percent": min(x["P_percent"] for x in arr),
            "P_max_percent": max(x["P_percent"] for x in arr),
            "P_range_percentage_points": max(x["P_percent"] for x in arr) - min(x["P_percent"] for x in arr),
            "curated_ground_state_matches": sum(bool(x["curated_ground_state_match"]) for x in arr)})

    for z in range(1, 119):
        chosen = selected[z]
        arr = by_z.get(z, [])
        match = next((x for x in arr if x["A"] == int(chosen["A"])), None)
        selected_output.append({
            "Z": z, "Symbol": chosen["Symbol"], "v6_2_selected_isotope": chosen["Isotope"],
            "selected_A": chosen["A"], "found_in_AME2020_numeric_mass_table": bool(match),
            "AME2020_mass_u": match["mass_u"] if match else "", "v6_2_mass_u": chosen["M"],
            "AME_minus_v6_2_mass_u": match["mass_u"] - float(chosen["M"]) if match else "",
            "AME_mass_estimated": match["AME_mass_estimated"] if match else "",
            "box_n_AME": match["n"] if match else "", "box_n_v6_2": box(float(chosen["M"]))[0]})

    curated_rows = [x for x in ame_rows if x["curated_ground_state_match"]]
    curated_abs_diffs = [abs(float(x["curated_mass_difference_u"])) for x in curated_rows]
    stable_rows = [x for x in curated_rows if str(x["NUBASE_half_life_text"]).strip().lower() == "stbl"]
    stable_by_z = defaultdict(list)
    for row in stable_rows:
        stable_by_z[row["Z"]].append(row)
    stable_multi_box = []
    for z, arr in sorted(stable_by_z.items()):
        box_values = sorted({x["n"] for x in arr})
        if len(box_values) > 1:
            stable_multi_box.append({
                "Z": z, "Symbol": arr[0]["Symbol"],
                "stable_nuclide_rows": len(arr), "box_n_values": box_values
            })
    box_invariant_violations = sum(
        not (x["L_u"] <= x["mass_u"] < x["U_u"] and 0.0 <= x["P_percent"] < 100.0)
        for x in ame_rows
    )
    if box_invariant_violations:
        raise RuntimeError(f"Binary Box invariant failed for {box_invariant_violations} AME rows")

    args.out_dir.mkdir(parents=True, exist_ok=True)
    write_csv(args.out_dir / "ame2020_all_nuclide_box_positions.csv", isotope_output)
    write_csv(args.out_dir / "ame2020_element_isotope_sensitivity.csv", element_output)
    write_csv(args.out_dir / "ame2020_selected_isotope_coverage.csv", selected_output)
    write_csv(args.out_dir / "ame2020_isotope_replacement_CZ_impact.csv", impact_output)
    write_csv(args.out_dir / "ame2020_rows_without_numeric_atomic_mass.csv", excluded)
    shutil.copy2(args.ame_file, args.out_dir / "mass_1.mas20.txt")

    mass_diffs = [abs(float(x["AME_minus_v6_2_mass_u"])) for x in selected_output
        if x["found_in_AME2020_numeric_mass_table"]]
    summary = {
        "constant_b_u": B,
        "source": "AME2020 mass_1.mas20 from Argonne National Laboratory / Atomic Mass Data Center",
        "source_file": args.ame_file.name,
        "source_sha256": hashlib.sha256(args.ame_file.read_bytes()).hexdigest(),
        "source_total_lines": sum(1 for _ in args.ame_file.open(encoding="ascii", errors="replace")),
        "ame_data_lines_with_Z_1_to_118": parsed_data_lines,
        "numeric_atomic_mass_rows_included": len(ame_rows),
        "rows_without_numeric_atomic_mass": len(excluded),
        "covered_elements": len(covered_z),
        "missing_Z_values": sorted(set(range(1, 119)) - set(covered_z)),
        "Z_min": min(covered_z), "Z_max": max(covered_z),
        "A_min": min(x["A"] for x in ame_rows), "A_max": max(x["A"] for x in ame_rows),
        "estimated_mass_rows": sum(bool(x["AME_mass_estimated"]) for x in ame_rows),
        "estimated_mass_uncertainty_rows": sum(bool(x["AME_uncertainty_estimated"]) for x in ame_rows),
        "rows_with_any_hash_marker_in_any_AME_field": sum(bool(x["AME_any_field_estimated"]) for x in ame_rows),
        "curated_atomic_mass_estimate_flag_agreements": sum(x["AME_mass_estimated"] == curated[(x["Z"], x["A"])]["AME_atomic_mass_estimated"] for x in ame_rows if (x["Z"], x["A"]) in curated),
        "curated_atomic_mass_estimate_flag_disagreements": sum(x["AME_mass_estimated"] != curated[(x["Z"], x["A"])]["AME_atomic_mass_estimated"] for x in ame_rows if (x["Z"], x["A"]) in curated),
        "duplicate_Z_A_keys": duplicate_keys,
        "v6_2_selected_isotopes_found": sum(x["found_in_AME2020_numeric_mass_table"] for x in selected_output),
        "v6_2_selected_isotopes_missing": [x for x in selected_output if not x["found_in_AME2020_numeric_mass_table"]],
        "max_abs_selected_mass_difference_u": max(mass_diffs) if mass_diffs else None,
        "curated_ground_state_matches_in_full_AME_table": len(curated_rows),
        "curated_mass_max_abs_difference_u": max(curated_abs_diffs) if curated_abs_diffs else None,
        "curated_mass_differences_over_1e-12_u": sum(x > 1e-12 for x in curated_abs_diffs),
        "stable_nubase_matched_nuclide_rows": len(stable_rows),
        "stable_nubase_matched_elements": len(stable_by_z),
        "stable_nubase_elements_spanning_multiple_boxes": stable_multi_box,
        "binary_box_invariant_violations": box_invariant_violations,
        "nuclides_with_P_below_1_percent": sum(x["P_percent"] < 1.0 for x in ame_rows),
        "nuclides_with_P_above_99_percent": sum(x["P_percent"] > 99.0 for x in ame_rows),
        "elements_spanning_multiple_boxes": sum(x["distinct_box_count"] > 1 for x in element_output),
        "elements_with_all_included_nuclides_in_one_box": sum(x["distinct_box_count"] == 1 for x in element_output),
        "C_Z_replacement_scenarios": len(ame_rows),
        "C_Z_rows_written": len(impact_output),
        "v6_2_C_Z_final_percent": reference_cz[max(ordered_z)],
        "scope_note": (
            "Includes every AME2020 mass_1.mas20 table entry for Z=1..118 with a numeric "
            "atomic mass, including entries marked estimated (#). It does not claim to include "
            "every possible nuclide, every isomeric state, or nuclides outside AME2020. "
            "NUBASE half-life labels are attached only where the curated ground-state table matches."
        )}
    (args.out_dir / "summary.json").write_text(json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8")
    lines = [
        "# Full AME2020 Binary Box isotope audit", "",
        f"- b = {B} u; v6.2 source and equations are unchanged",
        f"- Numeric AME2020 mass rows included: {len(ame_rows)}",
        f"- Elements covered: {len(covered_z)} (Z={min(covered_z)}–{max(covered_z)})",
        f"- Estimated mass rows marked with #: {summary['estimated_mass_rows']}",
        f"- v6.2 selected isotope matches: {summary['v6_2_selected_isotopes_found']}/118",
        f"- Elements with included nuclides spanning multiple boxes: {summary['elements_spanning_multiple_boxes']}", "",
        "## Interpretation boundary", "", summary["scope_note"], "",
        "## Outputs", "",
        "- ame2020_all_nuclide_box_positions.csv: every included nuclide and its n, L, U, P.",
        "- ame2020_element_isotope_sensitivity.csv: isotope spread per element.",
        "- ame2020_selected_isotope_coverage.csv: v6.2 selected-isotope reconciliation.",
        "- ame2020_isotope_replacement_CZ_impact.csv: cumulative C_Z after one-isotope substitutions.",
        "- ame2020_rows_without_numeric_atomic_mass.csv: AME entries excluded because mass is nonnumeric.",
        "- mass_1.mas20.txt: exact source file used.",
        "- summary.json: counts, coverage, source checksum, and scope."]
    (args.out_dir / "README.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(json.dumps(summary, indent=2, ensure_ascii=False))

if __name__ == "__main__":
    main()
