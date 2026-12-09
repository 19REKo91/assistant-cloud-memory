#!/usr/bin/env python3
import unittest
from nominal_approximate_sensitivity_v4 import rank_nominal_candidates, analyze


class NominalSensitivityTests(unittest.TestCase):
    def row(self, candidates, node="X-10"):
        import json
        return {
            "Nuclide": "X-10", "Node": node, "A": "10", "Z": "5", "Source_Line": "1",
            "Selection_Status": "Unresolved_Approximate_Competition",
            "Candidate_Outcomes_JSON": json.dumps(candidates)
        }

    def test_unique_nominal_maximum(self):
        row = self.row([
            {"outcome": "(10, 4)", "value": 80.0, "channels": ["B+"], "qualifiers": ["approximate"]},
            {"outcome": "(10, 6)", "value": 20.0, "channels": ["B-"], "qualifiers": ["point"]}
        ])
        winner, top, runner, status = rank_nominal_candidates(row)
        self.assertEqual(status, "UNIQUE_NOMINAL_MAXIMUM")
        self.assertEqual(winner["outcome"], "(10, 4)")
        self.assertEqual(runner["value"], 20.0)

    def test_nominal_tie_does_not_choose(self):
        row = self.row([
            {"outcome": "a", "value": 50.0, "channels": ["A"], "qualifiers": ["approximate"]},
            {"outcome": "b", "value": 50.0, "channels": ["B"], "qualifiers": ["point"]}
        ])
        winner, top, runner, status = rank_nominal_candidates(row)
        self.assertIsNone(winner)
        self.assertEqual(status, "NOMINAL_TIE")

    def test_missing_nominal_values_do_not_choose(self):
        row = self.row([
            {"outcome": "a", "value": None, "channels": ["A"], "qualifiers": ["derived_interval"]}
        ])
        winner, top, runner, status = rank_nominal_candidates(row)
        self.assertIsNone(winner)
        self.assertEqual(status, "INCOMPLETE_NOMINAL_VALUES")

    def test_one_numeric_candidate_and_one_null_is_not_ranked(self):
        row = self.row([
            {"outcome": "a", "value": 99.0, "channels": ["A"], "qualifiers": ["approximate"]},
            {"outcome": "b", "value": None, "channels": ["B"], "qualifiers": ["derived_interval"]}
        ])
        winner, top, runner, status = rank_nominal_candidates(row)
        self.assertIsNone(winner)
        self.assertEqual(status, "INCOMPLETE_NOMINAL_VALUES")

    def test_isomer_approximate_stop_is_included(self):
        ground = self.row([
            {"outcome": "a", "value": 80.0, "channels": ["A"], "qualifiers": ["approximate"]},
            {"outcome": "b", "value": 20.0, "channels": ["B"], "qualifiers": ["point"]}
        ])
        isomer = self.row([
            {"outcome": "gs", "value": 100.0, "channels": ["IT"], "qualifiers": ["approximate"]},
            {"outcome": "beta", "value": 0.05, "channels": ["B-"], "qualifiers": ["point"]},
            {"outcome": "unknown residual", "value": None, "channels": ["derived"], "qualifiers": ["derived_interval"]}
        ], node="X-10#i1")
        chains = [
            {"Terminal_Status": "UNRESOLVED_SELECTION",
             "Stop_Selection_Status": "Unresolved_Approximate_Competition",
             "End_Nuclide": "X-10"},
            {"Terminal_Status": "UNRESOLVED_SELECTION",
             "Stop_Selection_Status": "Unresolved_Approximate_Competition",
             "End_Nuclide": "X-10#i1"}
        ]
        details, report = analyze([ground], chains, [isomer])
        self.assertEqual(len(details), 2)
        self.assertEqual(report["chain_starts_represented_by_approximate_nodes"], 2)
        self.assertEqual(report["unmapped_approximate_stop_nodes"], [])
        self.assertEqual(report["chain_starts_at_nodes_with_unique_nominal_maximum"], 1)
        incomplete = next(x for x in details if x["Nominal_Sensitivity_Decision"] == "INCOMPLETE_NOMINAL_VALUES")
        self.assertIn('"outcome":"unknown residual"', incomplete["Unrankable_Candidates_JSON"])

    def test_only_approximate_competition_rows_are_included(self):
        selection = [self.row([
            {"outcome": "a", "value": 80.0, "channels": ["A"], "qualifiers": ["approximate"]},
            {"outcome": "b", "value": 20.0, "channels": ["B"], "qualifiers": ["point"]}
        ])]
        chains = [{
            "Terminal_Status": "UNRESOLVED_SELECTION",
            "Stop_Selection_Status": "Unresolved_Approximate_Competition",
            "End_Nuclide": "X-10"
        }]
        details, report = analyze(selection, chains, [])
        self.assertEqual(len(details), 1)
        self.assertEqual(report["chain_starts_at_nodes_with_unique_nominal_maximum"], 1)


if __name__ == "__main__":
    unittest.main()
