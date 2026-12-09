#!/usr/bin/env python3
"""Focused unit tests for the conservative NUBASE v4 parser."""
import importlib.util
import unittest
from pathlib import Path

SCRIPT = Path(__file__).with_name("reproduce_branch_selection_v4.py")
SPEC = importlib.util.spec_from_file_location("nubase_v4", SCRIPT)
V4 = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(V4)

class TestNubaseV4(unittest.TestCase):
    def test_ensdf_integer_uncertainty_scaling(self):
        x = V4.parse_value("=", "25.9 23")
        self.assertAlmostEqual(x["reported_value"], 25.9)
        self.assertAlmostEqual(x["uncertainty_minus"], 2.3)
        self.assertAlmostEqual(x["lower"], 23.6)
        self.assertAlmostEqual(x["upper"], 28.2)

    def test_decimal_uncertainty(self):
        x = V4.parse_value("=", "83.4 13.2")
        self.assertAlmostEqual(x["uncertainty_minus"], 13.2)
        self.assertAlmostEqual(x["lower"], 70.2)
        self.assertAlmostEqual(x["upper"], 96.6)

    def test_upper_and_lower_limits_are_intervals(self):
        upper = V4.parse_value("<", "22")
        lower = V4.parse_value(">", "55")
        self.assertEqual((upper["lower"], upper["upper"]), (0.0, 22.0))
        self.assertEqual((lower["lower"], lower["upper"]), (55.0, 100.0))

    def test_approximation_is_not_relabelled_exact(self):
        x = V4.parse_value("~", "88")
        self.assertEqual(x["qualifier"], "approximate")
        self.assertEqual(x["operator"], "~")

    def test_isotope_abundance_is_not_decay_branch(self):
        tokens = V4.tokenize("IS=100;B-=100;A ?")
        self.assertEqual([x[0] for x in tokens], ["B-", "A"])
        self.assertEqual(tokens[1][1], "?")

    def test_delayed_beta_minus_daughter_conservation(self):
        self.assertEqual(V4.daughter("B-n", 34, 11), (33, 12))

    def test_delayed_beta_plus_proton_daughter_conservation(self):
        self.assertEqual(V4.daughter("B+p", 23, 14), (22, 12))

    def test_alpha_daughter(self):
        self.assertEqual(V4.daughter("A", 238, 92), (234, 90))

    def test_fission_is_terminal_not_single_daughter(self):
        self.assertEqual(V4.daughter("SF", 256, 100), "TERMINAL:SF")

    def test_beta_delayed_fission_remains_in_beta_accounting(self):
        self.assertEqual(V4.classify_channel("B-SF"), "delayed_beta_minus")
        self.assertEqual(V4.classify_channel("B+SF"), "delayed_beta_plus")
        self.assertEqual(V4.daughter("B-SF", 278, 110), "TERMINAL:SF")

    def test_observed_unknown_is_distinct_from_unobserved(self):
        observed = V4.tokenize("B-=100;A=?")
        unobserved = V4.tokenize("B-=100;A ?")
        self.assertEqual(observed[1][1], "=?")
        self.assertEqual(unobserved[1][1], "?")

    def test_compound_unobserved_pd90_splits_into_two_modes(self):
        tokens = V4.tokenize("B+ ?; B+p ? 2p ?")
        self.assertEqual([x[0] for x in tokens], ["B+", "B+p", "2p"])
        self.assertEqual([x[1] for x in tokens], ["?", "?", "?"])
        self.assertEqual([x[3] for x in tokens], ["B+ ?", "B+p ? 2p ?", "B+p ? 2p ?"])
        self.assertEqual(V4.daughter("B+p", 90, 46), (89, 44))
        self.assertEqual(V4.daughter("2p", 90, 46), (88, 44))

    def test_nubase_branch_uncertainty_style(self):
        x = V4.parse_value("=", "12.1 23")
        self.assertAlmostEqual(x["uncertainty_minus"], 2.3)
        self.assertAlmostEqual(x["lower"], 9.8)
        self.assertAlmostEqual(x["upper"], 14.4)

if __name__ == "__main__":
    unittest.main(verbosity=2)
