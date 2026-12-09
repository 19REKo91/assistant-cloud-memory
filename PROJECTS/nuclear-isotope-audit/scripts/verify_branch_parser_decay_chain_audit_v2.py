#!/usr/bin/env python3
"""Independent integrity verifier for the 2026-12-09 NUBASE2020 audit outputs.

This script does NOT reselect decay branches or regenerate the three audit CSVs.
It independently checks source-row identity, ground-state coverage, box arithmetic,
chain continuity, endpoint consistency, and the published aggregate counts.
Only Python's standard library is required.
"""
from __future__ import annotations

import csv
import json
import math
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

B = 0.01691
MASS_EXCESS_KEV_PER_U = 931_494.10242
TOL = 2e-8
EXPECTED_SELECTION = {
    "Dominant_PointEstimate_No_Uncertainty": 2070,
    "Dominant_Approximate": 295,
    "Dominant_Resolved_1sigma": 262,
    "Dominant_Bound_Resolved": 98,
    "Unresolved_Overlapping_Intervals": 47,
    "Unresolved_Blocking_Channel": 55,
    "Unresolved_Tie": 2,
    "No_Quantified_Outcome": 476,
}
EXPECTED_ENDINGS = {
    "stable": 2473,
    "No_Quantified_Outcome": 550,
    "Unresolved_Overlapping_Intervals": 84,
    "Unresolved_Blocking_Channel": 95,
    "Unresolved_Tie": 3,
    "fission_or_SF": 100,
}


def fail(errors: list[str], message: str) -> None:
    errors.append(message)


def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open("r", encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def parse_number(value: str) -> float:
    cleaned = value.strip().replace("#", "")
    return float(cleaned)


def parse_nubase(path: Path):
    records = []
    by_name = {}
    source_record_count = 0
    with path.open("r", encoding="utf-8") as f:
        for line_number, line in enumerate(f, start=1):
            match = re.match(r"^(\d{3})\s+(\d{4})\s+(\S+)", line)
            if not match:
                continue
            source_record_count += 1
            mass_number = int(match.group(1))
            zzi = match.group(2)
            z = int(zzi[:3])
            isomer = int(zzi[3])
            name = match.group(3)
            if isomer != 0:
                continue
            if len(line) < 31:
                raise ValueError(f"Short ground-state source row at line {line_number}")
            mass_excess = parse_number(line[18:31])
            half_life = line[69:78].strip() if len(line) >= 78 else ""
            decay_modes = line[119:209].strip() if len(line) > 119 else ""
            mass_u = mass_number + mass_excess / MASS_EXCESS_KEV_PER_U
            row = {
                "A": mass_number,
                "Z": z,
                "name": name,
                "line": line_number,
                "half_life": half_life,
                "decay_modes": decay_modes,
                "mass_excess_keV": mass_excess,
                "mass_u": mass_u,
                "stable": half_life == "stbl",
            }
            if name in by_name:
                raise ValueError(f"Duplicate ground-state nuclide key: {name}")
            by_name[name] = row
            records.append(row)
    return records, by_name, source_record_count


def box(mass_u: float):
    if mass_u <= 0:
        raise ValueError(f"Non-positive mass: {mass_u}")
    n = math.floor(math.log2(mass_u / B))
    lower = B * (2 ** n)
    upper = 2 * lower
    p = (mass_u - lower) / lower * 100.0
    if not (lower <= mass_u < upper):
        raise AssertionError(f"Box inequality failed for M={mass_u}")
    return n, lower, upper, p


def near(a: str | float, b: float, tol: float = TOL) -> bool:
    try:
        return abs(float(a) - b) <= tol
    except (TypeError, ValueError):
        return False


def main() -> int:
    project = Path(__file__).resolve().parents[1]
    source_path = project / "data" / "raw" / "nubase_4.mas20.txt"
    output_dir = project / "outputs"
    branch_path = output_dir / "branch_selection_audit_v2.csv"
    summary_path = output_dir / "decay_chain_summary_v2.csv"
    steps_path = output_dir / "decay_chain_steps_v2.csv"
    errors: list[str] = []

    for path in (source_path, branch_path, summary_path, steps_path):
        if not path.is_file():
            print(f"ERROR: required file missing: {path}", file=sys.stderr)
            return 2

    raw_records, raw_by_name, source_record_count = parse_nubase(source_path)
    stable_records = [r for r in raw_records if r["stable"]]
    unstable_records = [r for r in raw_records if not r["stable"]]

    branch_rows = read_csv(branch_path)
    summary_rows = read_csv(summary_path)
    step_rows = read_csv(steps_path)

    # Coverage and key uniqueness.
    if source_record_count != 5843:
        fail(errors, f"Expected 5843 NUBASE data records, got {source_record_count}")
    if len(raw_records) != 3558:
        fail(errors, f"Expected 3558 ground-state records, got {len(raw_records)}")
    if len(stable_records) != 253:
        fail(errors, f"Expected 253 stable ground states, got {len(stable_records)}")
    if len(unstable_records) != 3305:
        fail(errors, f"Expected 3305 unstable ground states, got {len(unstable_records)}")
    if len(branch_rows) != 3305:
        fail(errors, f"Expected 3305 branch rows, got {len(branch_rows)}")
    if len(summary_rows) != 3305:
        fail(errors, f"Expected 3305 chain summaries, got {len(summary_rows)}")
    if len(step_rows) != 11659:
        fail(errors, f"Expected 11659 chain-step/event rows, got {len(step_rows)}")

    for label, rows in (("branch", branch_rows), ("summary", summary_rows)):
        names = [r.get("Nuclide" if label == "branch" else "Start_Nuclide", "") for r in rows]
        if len(names) != len(set(names)):
            fail(errors, f"Duplicate nuclide keys in {label} CSV")
        if any(not name for name in names):
            fail(errors, f"Blank nuclide key in {label} CSV")

    # Verify each branch row against the exact fixed-width NUBASE source row.
    branch_by_name = {r["Nuclide"]: r for r in branch_rows}
    for name, row in branch_by_name.items():
        src = raw_by_name.get(name)
        if src is None:
            fail(errors, f"{name}: no matching ground-state NUBASE record")
            continue
        if int(row["A"]) != src["A"] or int(row["Z"]) != src["Z"]:
            fail(errors, f"{name}: A/Z mismatch with NUBASE")
        if int(row["Source_Line"]) != src["line"]:
            fail(errors, f"{name}: source line mismatch ({row['Source_Line']} vs {src['line']})")
        if row["Raw_Decay_Modes"].strip() != src["decay_modes"]:
            fail(errors, f"{name}: raw decay-mode field differs from NUBASE")
    if set(branch_by_name) != {r["name"] for r in unstable_records}:
        missing = sorted({r["name"] for r in unstable_records} - set(branch_by_name))
        extra = sorted(set(branch_by_name) - {r["name"] for r in unstable_records})
        fail(errors, f"Branch/source coverage mismatch; missing={missing[:8]}, extra={extra[:8]}")

    selection_counts = Counter(r["Selection_Status"] for r in branch_rows)
    if dict(selection_counts) != EXPECTED_SELECTION:
        fail(errors, f"Selection status counts differ: {dict(selection_counts)}")

    # Build chain step groups and verify each step's source identity, box values,
    # daughter identity, arithmetic, and sequential continuity.
    steps_by_start: dict[str, list[dict[str, str]]] = defaultdict(list)
    daughter_transition_count = 0
    terminal_sf_count = 0
    box_delta_counts = Counter()

    for step in step_rows:
        start = step["Start_Nuclide"]
        steps_by_start[start].append(step)
        parent = raw_by_name.get(step["Parent"])
        if parent is None:
            fail(errors, f"{start}: missing parent record {step['Parent']}")
            continue
        if int(step["Parent_A"]) != parent["A"] or int(step["Parent_Z"]) != parent["Z"]:
            fail(errors, f"{start}: parent A/Z mismatch for {step['Parent']}")
        pn, _, _, pp = box(parent["mass_u"])
        if int(step["Parent_Box_n"]) != pn or not near(step["Parent_P"], pp):
            fail(errors, f"{start}: parent box/P mismatch for {step['Parent']}")

        daughter_name = step["Daughter"].strip()
        if daughter_name:
            daughter_transition_count += 1
            daughter = raw_by_name.get(daughter_name)
            if daughter is None:
                fail(errors, f"{start}: missing daughter record {daughter_name}")
                continue
            if int(step["Daughter_A"]) != daughter["A"] or int(step["Daughter_Z"]) != daughter["Z"]:
                fail(errors, f"{start}: daughter A/Z mismatch for {daughter_name}")
            dn, _, _, dp = box(daughter["mass_u"])
            if int(step["Daughter_Box_n"]) != dn or not near(step["Daughter_P"], dp):
                fail(errors, f"{start}: daughter box/P mismatch for {daughter_name}")
            actual_da = daughter["A"] - parent["A"]
            actual_dz = daughter["Z"] - parent["Z"]
            if int(step["Delta_A"]) != actual_da or int(step["Delta_Z"]) != actual_dz:
                fail(errors, f"{start}: delta A/Z mismatch on {step['Parent']} -> {daughter_name}")
            actual_dn = dn - pn
            if int(step["Delta_Box_n"]) != actual_dn:
                fail(errors, f"{start}: delta box mismatch on {step['Parent']} -> {daughter_name}")
            box_delta_counts[actual_dn] += 1
        else:
            terminal_sf_count += 1
            if "SF" not in step["Mode_Source"]:
                fail(errors, f"{start}: blank daughter without SF terminal event ({step['Mode_Source']})")

    if daughter_transition_count != 11559:
        fail(errors, f"Expected 11559 daughter transitions, got {daughter_transition_count}")
    if terminal_sf_count != 100:
        fail(errors, f"Expected 100 terminal SF events, got {terminal_sf_count}")
    if dict(box_delta_counts) != {0: 11516, -1: 43}:
        fail(errors, f"Unexpected one-step box transition counts: {dict(box_delta_counts)}")

    summary_by_start = {r["Start_Nuclide"]: r for r in summary_rows}
    if set(summary_by_start) != {r["name"] for r in unstable_records}:
        fail(errors, "Chain-summary keys do not exactly cover unstable ground states")

    end_counts = Counter(r["End_Reason"] for r in summary_rows)
    if dict(end_counts) != EXPECTED_ENDINGS:
        fail(errors, f"Chain end-reason counts differ: {dict(end_counts)}")

    net_counts = Counter()
    stable_net_counts = Counter()
    total_negative = 0
    for start, summary in summary_by_start.items():
        grouped = sorted(steps_by_start.get(start, []), key=lambda r: int(r["Step_No"]))
        if int(summary["Step_Count"]) != len(grouped):
            fail(errors, f"{start}: Step_Count does not equal step/event rows")
        if grouped:
            if grouped[0]["Parent"] != start:
                fail(errors, f"{start}: first step does not start at the chain parent")
            previous_daughter = None
            for step in grouped:
                if previous_daughter is not None and step["Parent"] != previous_daughter:
                    fail(errors, f"{start}: broken chain continuity before step {step['Step_No']}")
                previous_daughter = step["Daughter"].strip() or None
                if previous_daughter is None and step is not grouped[-1]:
                    fail(errors, f"{start}: SF terminal event is not the final step")
            last = grouped[-1]
            last_known = last["Daughter"].strip() or last["Parent"]
        else:
            last_known = start

        if summary["Endpoint_Nuclide"] != last_known:
            fail(errors, f"{start}: summary endpoint {summary['Endpoint_Nuclide']} != last known {last_known}")

        start_src = raw_by_name.get(start)
        end_src = raw_by_name.get(summary["Endpoint_Nuclide"])
        if start_src is None or end_src is None:
            fail(errors, f"{start}: missing start or endpoint source record")
            continue
        sn, _, _, sp = box(start_src["mass_u"])
        en, _, _, ep = box(end_src["mass_u"])
        if int(summary["Start_Box_n"]) != sn or not near(summary["Start_P"], sp):
            fail(errors, f"{start}: summary start box/P mismatch")
        if int(summary["Endpoint_Box_n"]) != en or not near(summary["Endpoint_P"], ep):
            fail(errors, f"{start}: summary endpoint box/P mismatch")
        net = en - sn
        if int(summary["Net_Delta_n"]) != net:
            fail(errors, f"{start}: summary net delta-n mismatch")
        net_counts[net] += 1
        if net < 0:
            total_negative += 1
        if summary["End_Reason"] == "stable":
            if not end_src["stable"]:
                fail(errors, f"{start}: stable endpoint is not marked stable in NUBASE")
            stable_net_counts[net] += 1
        elif summary["End_Reason"] == "fission_or_SF":
            if not grouped or "SF" not in grouped[-1]["Mode_Source"]:
                fail(errors, f"{start}: SF end reason lacks terminal SF event")

    if sum(net_counts.values()) != 3305:
        fail(errors, "Net delta-n tally does not cover all chains")
    if total_negative != 38:
        fail(errors, f"Expected 38 negative net-delta-n chains, got {total_negative}")
    if stable_net_counts[-1] != 15 or stable_net_counts[-2] != 5:
        fail(errors, f"Stable endpoint net-delta-n counts differ: {dict(stable_net_counts)}")

    report = {
        "source_records": source_record_count,
        "ground_state_records": len(raw_records),
        "stable_ground_states": len(stable_records),
        "unstable_ground_states": len(unstable_records),
        "branch_rows": len(branch_rows),
        "chain_summary_rows": len(summary_rows),
        "chain_step_event_rows": len(step_rows),
        "daughter_transitions": daughter_transition_count,
        "terminal_sf_events": terminal_sf_count,
        "selection_status_counts": dict(sorted(selection_counts.items())),
        "chain_end_reason_counts": dict(sorted(end_counts.items())),
        "one_step_box_delta_counts": dict(sorted(box_delta_counts.items())),
        "stable_endpoint_net_delta_n_counts": dict(sorted(stable_net_counts.items())),
        "negative_net_delta_n_chains": total_negative,
        "all_checks_passed": not errors,
        "errors": errors,
    }
    print(json.dumps(report, ensure_ascii=False, indent=2))
    if errors:
        return 1
    summary_output = output_dir / "branch_parser_decay_chain_verification_v2.json"
    summary_output.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"VERIFICATION_JSON={summary_output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
