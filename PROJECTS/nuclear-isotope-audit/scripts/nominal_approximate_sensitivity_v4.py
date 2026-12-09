#!/usr/bin/env python3
"""Non-authoritative nominal sensitivity for v4 approximate competitions.

This module does not modify the official v4 selection. Values attached to '~'
are reported nominal figures, not central estimates or confidence intervals.
The analysis asks what a largest-nominal-value rule would choose at each
unresolved approximate node, including reachable isomer nodes. It does not
reconstruct counterfactual downstream paths.
"""
import csv
import json
from collections import Counter
from pathlib import Path

TOL = 1e-12


def read_csv(path):
    with path.open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def rank_nominal_candidates(row):
    candidates = json.loads(row["Candidate_Outcomes_JSON"])
    # A null value is an unrankable candidate, not a candidate to ignore.
    # Ignoring it could silently discard a possible dominant competitor.
    if any(item.get("value") is None for item in candidates):
        return None, None, None, "INCOMPLETE_NOMINAL_VALUES"
    ranked = [{
        "outcome": item["outcome"],
        "value": float(item["value"]),
        "channels": item.get("channels", []),
        "qualifiers": item.get("qualifiers", []),
    } for item in candidates]
    ranked.sort(key=lambda x: (-x["value"], x["outcome"]))
    if not ranked:
        return None, None, None, "NO_NUMERIC_NOMINAL_VALUE"
    top = ranked[0]
    tied = len(ranked) > 1 and abs(top["value"] - ranked[1]["value"]) <= TOL
    if tied:
        return None, top, ranked[1], "NOMINAL_TIE"
    runner_up = ranked[1] if len(ranked) > 1 else None
    return top, top, runner_up, "UNIQUE_NOMINAL_MAXIMUM"


def analyze(selection_rows, chain_rows, isomer_rows):
    ground_approx = [
        row for row in selection_rows
        if row["Selection_Status"] == "Unresolved_Approximate_Competition"
    ]
    isomer_approx = [
        row for row in isomer_rows
        if row["Selection_Status"] == "Unresolved_Approximate_Competition"
    ]
    ground_names = [row["Nuclide"] for row in ground_approx]
    isomer_names = [row["Node"] for row in isomer_approx]
    if len(ground_names) != len(set(ground_names)):
        raise ValueError("Duplicate ground-state nuclides in approximate-competition rows")
    if len(isomer_names) != len(set(isomer_names)):
        raise ValueError("Duplicate isomer nodes in approximate-competition rows")
    if set(ground_names) & set(isomer_names):
        raise ValueError("Ground-state and isomer node identifiers overlap")

    chain_counts = Counter()
    for row in chain_rows:
        if (row["Terminal_Status"] == "UNRESOLVED_SELECTION"
                and row["Stop_Selection_Status"] == "Unresolved_Approximate_Competition"):
            chain_counts[row["End_Nuclide"]] += 1

    records = []
    for row in ground_approx:
        records.append(("ground_state", row["Nuclide"], row))
    for row in isomer_approx:
        records.append(("isomer", row["Node"], row))

    details = []
    status_counts = Counter()
    winner_qualifiers = Counter()
    for source_type, node_name, row in sorted(records, key=lambda x: x[1]):
        winner, top, runner, decision = rank_nominal_candidates(row)
        status_counts[decision] += 1
        if winner:
            winner_qualifiers["approximate" if "approximate" in winner["qualifiers"] else "non_approximate"] += 1
        unrankable_candidates = [item for item in json.loads(row["Candidate_Outcomes_JSON"]) if item.get("value") is None]
        details.append({
            "Node": node_name,
            "Source_Type": source_type,
            "Nuclide": row["Nuclide"],
            "A": row["A"],
            "Z": row["Z"],
            "Source_Line": row["Source_Line"],
            "Nominal_Sensitivity_Decision": decision,
            "Nominal_Winner_Outcome": winner["outcome"] if winner else "",
            "Nominal_Winner_Channels": ";".join(winner["channels"]) if winner else "",
            "Nominal_Winner_Reported_Value_Percent": winner["value"] if winner else "",
            "Nominal_Winner_Qualifiers": ";".join(winner["qualifiers"]) if winner else "",
            "Unrankable_Candidates_JSON": json.dumps(unrankable_candidates, ensure_ascii=False, separators=(",", ":")) if unrankable_candidates else "",
            "Runner_Up_Outcome": runner["outcome"] if runner else "",
            "Runner_Up_Reported_Value_Percent": runner["value"] if runner else "",
            "Nominal_Gap_Percentage_Points": (winner["value"] - runner["value"]) if winner and runner else "",
            "Officially_Stopped_Chain_Starts": chain_counts[node_name],
            "Interpretation": "Nominal sensitivity only; '~' is not a measured central estimate or confidence interval."
        })

    unique_start_count = sum(
        x["Officially_Stopped_Chain_Starts"] for x in details
        if x["Nominal_Sensitivity_Decision"] == "UNIQUE_NOMINAL_MAXIMUM"
    )
    nonunique_start_count = sum(
        x["Officially_Stopped_Chain_Starts"] for x in details
        if x["Nominal_Sensitivity_Decision"] != "UNIQUE_NOMINAL_MAXIMUM"
    )
    represented_starts = sum(x["Officially_Stopped_Chain_Starts"] for x in details)
    report = {
        "scope": "Separate non-authoritative sensitivity analysis; official v4 outputs remain unchanged.",
        "ground_state_approximate_competition_nuclides": len(ground_approx),
        "isomer_approximate_competition_nodes": len(isomer_approx),
        "total_approximate_competition_nodes": len(records),
        "decision_counts": dict(sorted(status_counts.items())),
        "unique_nominal_maximum_count": status_counts["UNIQUE_NOMINAL_MAXIMUM"],
        "nominal_tie_count": status_counts["NOMINAL_TIE"],
        "no_numeric_nominal_value_count": status_counts["NO_NUMERIC_NOMINAL_VALUE"],
        "incomplete_nominal_candidate_set_count": status_counts["INCOMPLETE_NOMINAL_VALUES"],
        "unique_winner_qualifier_counts": dict(sorted(winner_qualifiers.items())),
        "official_chain_starts_stopped_at_approximate_competition": sum(chain_counts.values()),
        "distinct_approximate_stop_nodes_reached_by_chains": len(chain_counts),
        "chain_starts_represented_by_approximate_nodes": represented_starts,
        "chain_starts_at_nodes_with_unique_nominal_maximum": unique_start_count,
        "chain_starts_at_nodes_without_unique_nominal_maximum": nonunique_start_count,
        "unmapped_approximate_stop_nodes": sorted(set(chain_counts) - {x[1] for x in records}),
        "limitation": "Counts identify chain starts whose first official stop node has a unique nominal maximum. They do not predict downstream daughters, endpoints, half-lives, or full-chain completion."
    }
    return details, report


def main():
    root = Path(__file__).resolve().parents[1]
    out = root / "outputs"
    selection = read_csv(out / "branch_selection_v4.csv")
    chains = read_csv(out / "decay_chains_v4_summary.csv")
    isomers = read_csv(out / "isomer_branch_selection_v4.csv")
    details, report = analyze(selection, chains, isomers)
    if report["ground_state_approximate_competition_nuclides"] != 110:
        raise SystemExit("Expected 110 ground-state approximate-competition nuclides")
    if report["isomer_approximate_competition_nodes"] != 1:
        raise SystemExit("Expected one reachable isomer approximate-competition node")
    if report["official_chain_starts_stopped_at_approximate_competition"] != 454:
        raise SystemExit(
            "Expected 454 official chain starts stopped at approximate competition, got "
            + str(report["official_chain_starts_stopped_at_approximate_competition"])
        )
    if report["unmapped_approximate_stop_nodes"]:
        raise SystemExit("Approximate stop nodes missing from selection ledgers: "
                         + str(report["unmapped_approximate_stop_nodes"]))
    if report["chain_starts_represented_by_approximate_nodes"] != 454:
        raise SystemExit("Not all 454 approximate-stop chain starts were mapped to ground/isomer nodes")
    with (out / "nominal_approximate_sensitivity_v4.csv").open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(details[0].keys()))
        writer.writeheader()
        writer.writerows(details)
    (out / "nominal_approximate_sensitivity_v4.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
