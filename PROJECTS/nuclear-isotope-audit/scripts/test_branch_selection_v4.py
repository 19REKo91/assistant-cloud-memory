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
    @staticmethod
    def group(outcome, value, lower, upper, qualifier="point", has_uncertainty=False):
        return {"outcome":outcome,"value":value,"lower":lower,"upper":upper,
                "qualifiers":[qualifier],"all_have_reported_uncertainty":has_uncertainty,
                "channel_count":1}

    def test_strict_interval_dominance(self):
        groups=[self.group("daughter_A",80,78,82,has_uncertainty=True),
                self.group("daughter_B",20,18,22,has_uncertainty=True)]
        self.assertEqual(V4.select_outcome(groups,[]),("Resolved_1sigma","daughter_A"))

    def test_equal_exact_branches_are_a_tie(self):
        groups=[self.group("daughter_A",50,50,50),self.group("daughter_B",50,50,50)]
        self.assertEqual(V4.select_outcome(groups,[]),("Unresolved_Tie",""))

    def test_overlapping_intervals_do_not_select(self):
        groups=[self.group("daughter_A",52,48,56,has_uncertainty=True),
                self.group("daughter_B",48,44,52,has_uncertainty=True)]
        self.assertEqual(V4.select_outcome(groups,[]),("Unresolved_Overlapping_Intervals",""))

    def test_limits_can_resolve_only_when_intervals_separate(self):
        groups=[self.group("lower_bounded",55,55,100,"lower_limit"),
                self.group("upper_bounded",22,0,22,"upper_limit")]
        self.assertEqual(V4.select_outcome(groups,[]),("Resolved_By_Bounds","lower_bounded"))

    def test_approximate_competition_is_not_ranked(self):
        groups=[self.group("approximate",88,88,88,"approximate"),
                self.group("exact",12,12,12)]
        self.assertEqual(V4.select_outcome(groups,[]),("Unresolved_Approximate_Competition",""))

    def test_beta_delayed_branch_is_subtracted_from_primary(self):
        primary={**V4.parse_value("=","100"),"channel":"B-","outcome":(34,12),"class":"primary_beta_or_capture"}
        delayed={**V4.parse_value("=","20 23"),"channel":"B-n","outcome":(33,12),"class":"delayed_beta_minus"}
        residual,error=V4.derive_primary_residual([primary],[delayed],"B-",(34,12))
        self.assertIsNone(error)
        self.assertAlmostEqual(residual["reported_value"],80.0)
        self.assertAlmostEqual(residual["lower"],77.7)
        self.assertAlmostEqual(residual["upper"],82.3)
        self.assertEqual(residual["outcome"],(34,12))

    def test_beta_delayed_branch_can_remove_all_ground_state_feeding(self):
        primary={**V4.parse_value("=","100"),"channel":"B+","outcome":(8,4),"class":"primary_beta_or_capture"}
        delayed={**V4.parse_value("=","100"),"channel":"B+A","outcome":(4,2),"class":"delayed_beta_plus"}
        residual,error=V4.derive_primary_residual([primary],[delayed],"B+",(8,4))
        self.assertIsNone(error)
        self.assertEqual(residual["reported_value"],0.0)
        self.assertEqual((residual["lower"],residual["upper"]),(0.0,0.0))

    def test_missing_primary_beta_blocks_residual(self):
        residual,error=V4.derive_primary_residual([],[{"reported_value":20,"lower":20,"upper":20,"channel":"B-n"}],"B-",(10,5))
        self.assertIsNone(residual)
        self.assertEqual(error,"missing_or_multiple_primary_beta")

    def test_bounded_delayed_branch_does_not_create_fake_central_residual(self):
        primary={**V4.parse_value("=","100"),"channel":"B-"}
        delayed={**V4.parse_value(">","55"),"channel":"B-n"}
        residual,error=V4.derive_primary_residual([primary],[delayed],"B-",(10,5))
        self.assertIsNone(error)
        self.assertIsNone(residual["reported_value"])
        self.assertEqual((residual["lower"],residual["upper"]),(0.0,45.0))

    def test_approximate_delayed_branch_does_not_create_fake_central_residual(self):
        primary={**V4.parse_value("=","100"),"channel":"B-"}
        delayed={**V4.parse_value("~","50"),"channel":"B-n"}
        residual,error=V4.derive_primary_residual([primary],[delayed],"B-",(10,5))
        self.assertIsNone(error)
        self.assertIsNone(residual["reported_value"])
        self.assertEqual((residual["lower"],residual["upper"]),(0.0,100.0))

    def test_blocker_prevents_selection(self):
        groups=[self.group("daughter_A",100,100,100)]
        self.assertEqual(V4.select_outcome(groups,["delayed_branch_accounting_required"]),
                         ("Review_Required",""))

    def test_observed_unknown_has_own_status(self):
        groups=[self.group("daughter_A",100,100,100)]
        self.assertEqual(V4.select_outcome(groups,["observed_unknown:A"]),
                         ("Unresolved_Observed_Unknown",""))

    def test_unknown_channel_does_not_hide_other_review_blockers(self):
        groups=[self.group("daughter_A",100,100,100)]
        blockers=["observed_unknown:A","Bplus_EC_eplus_relationship_review"]
        self.assertEqual(V4.select_outcome(groups,blockers),("Review_Required",""))

    def test_unknown_channel_without_quantified_competitor_is_still_unresolved(self):
        self.assertEqual(V4.select_outcome([],["observed_unknown:A"]),
                         ("Unresolved_Observed_Unknown",""))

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
        self.assertEqual((x["lower"],x["upper"]),(0.0,100.0))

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
