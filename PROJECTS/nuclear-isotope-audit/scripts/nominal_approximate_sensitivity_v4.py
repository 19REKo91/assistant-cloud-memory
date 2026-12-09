#!/usr/bin/env python3
"""Non-authoritative nominal sensitivity for v4 approximate competitions.

This module does not modify the official v4 selection. Values attached to '~'
are reported nominal figures, not central estimates or confidence intervals.
The analysis only asks what a largest-nominal-value rule would choose at the
first unresolved node; it does not reconstruct counterfactual downstream paths.
"""
import csv
import json
from collections import Counter, defaultdict
from pathlib import Path

TOL = 1e-12


def read_csv(path):
    with path.open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def rank_nominal_candidates(row):
    candidates = json.loads(row["Candidate_Outcomes_JSON"])
    ranked = []
    for item in candidates:
        value = item.get("value")
        if value is None:
            continue
        ranked.append({
            "outcome": item["outcome"],
            "value": float(value),
            "channels": item.get("channels", []),
            "qualifiers": item.get("qualifiers", []),
        })
    ranked.sort(key=lambda x: (-x["value"], x["outcome"]))
    if not ranked:
        return None, None, None, "NO_NUMERIC_NOMINAL_VALUE"
    top = ranked[0]
    tied = len(ranked) > 1 and abs(top["value"] - ranked[1]["value"]) <= TOL
    if tied:
        return None, top, ranked[1], "NOMINAL_TIE"
    runner_up = ranked[1] if len(ranked) > 1 else None
    return top, top, runner_up, "UNIQUE_NOMINAL_MAXIMUM"


def analyze(selection_rows, chain_rows):
    approximate = [
        row for row in selection_rows
        if row["Selection_Status"] == "Unresolved_Approximate_Competition"
    ]
    if len(approximate) != len({row["Nuclide"] for row in approximate}):
        raise ValueError("Duplicate nuclides in approximate-competition selection rows")

    chain_counts = Counter()
    for row in chain_rows:
        if (row["Terminal_Status"] == "UNRESOLVED_SELECTION"
                and row["Stop_Selection_Status"] == "Unresolved_Approximate_Competition"):
            chain_counts[row["End_Nuclide"]] += 1

    details = []
    status_counts = Counter()
    winner_qualifiers = Counter()
    for row in sorted(approximate, key=lambda x: (int(x["Z"]), int(x["A"]))):
        winner, top, runner, decision = rank_nominal_candidates(row)
        status_counts[decision] += 1
        if winner:
            winner_qualifiers["approximate" if "approximate" in winner["qualifiers"] else "non_approximate"] += 1
        details.append({
            "Nuclide": row["Nuclide"],
            "A": row["A"],
            "Z": row["Z"],
            "Source_Line": row["Source_Line"],
            "Nominal_Sensitivity_Decision": decision,
            "Nominal_Winner_Outcome": winner["outcome"] if winner else "",
            "Nominal_Winner_Channels": ";".join(winner["channels"]) if winner else "",
            "Nominal_Winner_Reported_Value_Percent": winner["value"] if winner else "",
            "Nominal_Winner_Qualifiers": ";".join(winner["qualifiers"]) if winner else "",
            "Runner_Up_Outcome": runner["outcome"] if runner else "",
            "Runner_Up_Reported_Value_Percent": runner["value"] if runner else "",
            "Nominal_Gap_Percentage_Points": (winner["value"] - runner["value"]) if winner and runner else "",
            "Officially_Stopped_Chain_Starts": chain_counts[row["Nuclide"]],
            "Interpretation": "Nominal sensitivity only; '~' is not a measured central estimate or confidence interval."
        })

    report = {
        "scope": "Separate non-authoritative sensitivity analysis; official v4 outputs remain unchanged.",
        "approximate_competition_nuclides": len(approximate),
        "decision_counts": dict(sorted(status_counts.items())),
        "unique_nominal_maximum_count": status_counts["UNIQUE_NOMINAL_MAXIMUM"],
        "nominal_tie_count": status_counts["NOMINAL_TIE"],
        "no_numeric_nominal_value_count": status_counts["NO_NUMERIC_NOMINAL_VALUE"],
        "unique_winner_qualifier_counts": dict(sorted(winner_qualifiers.items())),
        "official_chain_starts_stopped_at_approximate_competition": sum(chain_counts.values()),
        "distinct_approximate_stop_nuclides_reached_by_chains": len(chain_counts),
        "chain_starts_at_nuclides_with_unique_nominal_maximum": sum(
            x["Officially_Stopped_Chain_Starts"] for x in details
            if x["Nominal_Sensitivity_Decision"] == "UNIQUE_NOMINAL_MAXIMUM"
        ),
        "chain_starts_at_nuclides_without_unique_nominal_maximum": sum(
            x["Officially_Stopped_Chain_Starts"] for x in details
            if x["Nominal_Sensitivity_Decision"] != "UNIQUE_NOMINAL_MAXIMUM"
        ),
        "limitation": "Counts identify chain starts whose first official stop node has a unique nominal maximum. They do not predict downstream daughters, endpoints, half-lives, or full-chain completion."
    }
    return details, report


def main():
    root = Path(__file__).resolve().parents[1]
    out = root / "outputs"
    selection = read_csv(out / "branch_selection_v4.csv")
    chains = read_csv(out / "decay_chains_v4_summary.csv")
    details, report = analyze(selection, chains)
    if len(details) != 110:
        raise SystemExit(f"Expected 110 approximate-competition nuclides, got {len(details)}")
    if report["official_chain_starts_stopped_at_approximate_competition"] != 454:
        raise SystemExit(
            "Expected 454 official chain starts stopped at approximate competition, got "
            + str(report["official_chain_starts_stopped_at_approximate_competition"])
        )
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
