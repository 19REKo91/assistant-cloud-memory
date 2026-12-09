#!/usr/bin/env python3
"""Focused unit tests for the conservative NUBASE v4 parser."""
import importlib.util
import unittest
from pathlib import Path

SCRIPT = Path(__file__).with_name("reproduce_branch_selection_v4.py")
SPEC = importlib.util.spec_from_file_location("nubase_v4", SCRIPT)
V4 = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(V4)

SOURCE = SCRIPT.parents[1] / "data" / "raw" / "nubase_4.mas20.txt"

def find_ground_state(name):
    for line_no,line in enumerate(SOURCE.read_text(encoding="utf-8").splitlines(),1):
        record=V4.fixed_record(line,line_no)
        if record and record["Nuclide"]==name:
            return record
    raise AssertionError(f"Missing ground-state source record: {name}")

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

    def test_derived_residual_dominance_is_not_mislabelled_as_point_estimate(self):
        derived=self.group("direct_beta_residual",58.988,51.982,65.994,"derived_interval")
        alpha=self.group("alpha",41,34,48,has_uncertainty=True)
        fission=self.group("delayed_fission",0.012,0.006,0.018,has_uncertainty=True)
        self.assertEqual(V4.select_outcome([derived,alpha,fission],[]),
                         ("Resolved_By_Conservative_Intervals","direct_beta_residual"))

    def test_approximate_competition_is_not_ranked(self):
        groups=[self.group("approximate",88,88,88,"approximate"),
                self.group("exact",12,12,12)]
        self.assertEqual(V4.select_outcome(groups,[]),("Unresolved_Approximate_Competition",""))

    def test_beta_delayed_branch_is_subtracted_from_primary(self):
        primary={**V4.parse_value("=","100"),"channel":"B-","outcome":(34,12),"class":"primary_beta_or_capture"}
        delayed={**V4.parse_value("=","20.0 23"),"channel":"B-n","outcome":(33,12),"class":"delayed_beta_minus"}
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

    def test_bplus_ec_positron_components_are_not_double_counted(self):
        parsed=[
            {**V4.parse_value("=","100"),"channel":"B+"},
            {**V4.parse_value("=","90.57 8"),"channel":"EC"},
            {**V4.parse_value("=","9.43 6"),"channel":"e+"},
        ]
        self.assertEqual(V4.resolve_bplus_components(parsed),({"EC","e+"},None,"aggregate_with_measured_components"))

    def test_inconsistent_bplus_components_require_review(self):
        parsed=[
            {**V4.parse_value("=","100"),"channel":"B+"},
            {**V4.parse_value("=","70"),"channel":"EC"},
            {**V4.parse_value("=","20"),"channel":"e+"},
        ]
        components,error,mode=V4.resolve_bplus_components(parsed)
        self.assertEqual(components,set())
        self.assertEqual(error,"component_sum_inconsistent_with_Bplus")
        self.assertEqual(mode,"review")

    def test_incomplete_bplus_components_require_review(self):
        parsed=[
            {**V4.parse_value("=","39"),"channel":"B+"},
            {**V4.parse_value("=","20"),"channel":"EC"},
        ]
        self.assertEqual(V4.resolve_bplus_components(parsed),(set(),"ambiguous_Bplus_and_EC_without_eplus","review"))

    def test_separate_ec_and_positron_without_aggregate_bplus_are_retained(self):
        parsed=[
            {**V4.parse_value("=","90"),"channel":"EC"},
            {**V4.parse_value("=","10"),"channel":"e+"},
        ]
        self.assertEqual(V4.resolve_bplus_components(parsed),(set(),None,"no_aggregate_component_overlap"))

    def test_full_bplus_aggregate_with_single_component_records(self):
        expected={"117I":{"e+"},"140Tb":{"EC"},"142Sm":{"e+"},"190Ir":{"e+"}}
        for name,components in expected.items():
            record=find_ground_state(name)
            parsed=[]
            for channel,operator,payload,_ in V4.tokenize(record["Raw_Decay_Modes"]):
                if operator not in ("?","=?","UNPARSED"):
                    parsed.append({**V4.parse_value(operator,payload),"channel":channel,
                                   "class":V4.classify_channel(channel)})
            self.assertEqual(V4.resolve_bplus_components(parsed),
                             (components,None,"aggregate_with_measured_components"),msg=name)

    def test_164ho_ec_and_bplus_are_separate_primary_components(self):
        record=find_ground_state("164Ho")
        parsed=[]
        for channel,operator,payload,_ in V4.tokenize(record["Raw_Decay_Modes"]):
            parsed.append({**V4.parse_value(operator,payload),"channel":channel,
                           "class":V4.classify_channel(channel)})
        self.assertEqual(V4.resolve_bplus_components(parsed),(set(),None,"separate_EC_and_positron"))

    def test_164tm_bplus_is_aggregate_of_ec_and_positron(self):
        record=find_ground_state("164Tm")
        parsed=[]
        for channel,operator,payload,_ in V4.tokenize(record["Raw_Decay_Modes"]):
            parsed.append({**V4.parse_value(operator,payload),"channel":channel,
                           "class":V4.classify_channel(channel)})
        self.assertEqual(V4.resolve_bplus_components(parsed),
                         ({"EC","e+"},None,"aggregate_with_measured_components"))

    def test_228np_beta_delayed_fission_subtracts_from_ec_parent(self):
        record=find_ground_state("228Np")
        parsed=[]
        delayed=[]
        for channel,operator,payload,_ in V4.tokenize(record["Raw_Decay_Modes"]):
            item={**V4.parse_value(operator,payload),"channel":channel,
                  "class":V4.classify_channel(channel),
                  "outcome":V4.daughter(channel,record["A"],record["Z"])}
            if item["class"].startswith("delayed_"):
                delayed.append(item)
            else:
                parsed.append(item)
        excluded,error,mode=V4.resolve_bplus_components(parsed)
        self.assertIsNone(error)
        self.assertEqual(mode,"no_aggregate_component_overlap")
        parent,replace,error=V4.resolve_beta_plus_parent(
            parsed,[],[],error,mode,V4.daughter("B+",record["A"],record["Z"]))
        self.assertIsNone(error)
        self.assertEqual(replace,{"EC"})
        self.assertEqual(parent["channel"],"B+ [EC]")
        residual,error=V4.derive_primary_residual(
            [parent],delayed,parent["channel"],V4.daughter("B+",record["A"],record["Z"]),
            residual_label="B+ [residual]")
        self.assertIsNone(error)
        self.assertAlmostEqual(residual["reported_value"],58.988)
        self.assertAlmostEqual(residual["lower"],51.982)
        self.assertAlmostEqual(residual["upper"],65.994)
        self.assertEqual(residual["channel"],"B+ [residual]")
        self.assertEqual(residual["derived_from"],["B+ [EC]","B+SF"])


    def test_all_raw_bplus_ec_positron_decompositions_are_classified(self):
        count=0
        valid=0
        review=[]
        for line_no,line in enumerate(SOURCE.read_text(encoding="utf-8").splitlines(),1):
            record=V4.fixed_record(line,line_no)
            if not record or record["Stable"]:
                continue
            tokens=V4.tokenize(record["Raw_Decay_Modes"])
            names={x[0] for x in tokens}
            if {"B+","EC","e+"}.issubset(names):
                parsed=[]
                for channel,operator,payload,_ in tokens:
                    if operator not in ("?","=?","UNPARSED"):
                        parsed.append({**V4.parse_value(operator,payload),"channel":channel,
                                       "class":V4.classify_channel(channel)})
                result=V4.resolve_bplus_components(parsed)
                if result==({"EC","e+"},None,"aggregate_with_measured_components"):
                    valid+=1
                else:
                    review.append((record["Nuclide"],result))
                count+=1
        self.assertEqual(count,20)
        self.assertEqual(valid,20)
        self.assertEqual(review,[])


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

    def test_8be_is_symmetric_two_alpha_split(self):
        self.assertEqual(V4.daughter("A", 8, 4), "TERMINAL:SYMMETRIC_ALPHA_SPLIT")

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

    def test_source_anchor_23si_and_34na(self):
        si=find_ground_state("23Si")
        self.assertEqual([x[0] for x in V4.tokenize(si["Raw_Decay_Modes"])],["B+","B+p","B+2p"])
        na=find_ground_state("34Na")
        tokens=V4.tokenize(na["Raw_Decay_Modes"])
        self.assertEqual([x[0] for x in tokens],["B-","B-2n","B-n"])
        self.assertEqual([V4.classify_channel(x[0]) for x in tokens],
                         ["primary_beta_or_capture","delayed_beta_minus","delayed_beta_minus"])

    def test_nubase_state_feeding_split_parser(self):
        self.assertEqual(V4.parse_state_feeding("100[gs=0,m=100]"),{"gs":0.0,"m":100.0,"channel_total":100.0})
        self.assertEqual(V4.parse_state_feeding("100[gs=12,m=88]"),{"gs":12.0,"m":88.0,"channel_total":100.0})
        with self.assertRaises(ValueError):
            V4.parse_state_feeding("100[gs=12,m=80]")

    def test_24ne_ground_state_parent_selects_isomeric_daughter(self):
        record=find_ground_state("24Ne")
        channel,operator,payload,_=V4.tokenize(record["Raw_Decay_Modes"])[0]
        item={**V4.parse_value(operator,payload),"channel":channel,
              "outcome":V4.daughter(channel,record["A"],record["Z"]),
              "class":V4.classify_channel(channel),
              "state_feeding":V4.parse_state_feeding(payload)}
        split=V4.split_state_feeding(item)
        self.assertEqual(len(split),1)
        self.assertEqual(split[0]["outcome"],"STATE:M:(24, 11)")
        self.assertEqual(split[0]["reported_value"],100.0)

    def test_77ga_state_split_selects_m_isomer_as_dominant(self):
        record=find_ground_state("77Ga")
        channel,operator,payload,_=V4.tokenize(record["Raw_Decay_Modes"])[0]
        item={**V4.parse_value(operator,payload),"channel":channel,
              "outcome":V4.daughter(channel,record["A"],record["Z"]),
              "class":V4.classify_channel(channel),
              "state_feeding":V4.parse_state_feeding(payload)}
        split=V4.split_state_feeding(item)
        self.assertEqual([x["reported_value"] for x in split],[12.0,88.0])
        self.assertEqual(V4.select_outcome([
            {"outcome":x["outcome"],"value":x["reported_value"],"lower":x["lower"],"upper":x["upper"],
             "qualifiers":[x["qualifier"]],"all_have_reported_uncertainty":x["has_reported_uncertainty"],
             "channel_count":1} for x in split],[]),
            ("Nominal_PointEstimate","STATE:M:(77, 32)"))

    def test_24ne_and_77ga_source_records_keep_isomer_feeding(self):
        for name,expected in (("24Ne",{"gs":0.0,"m":100.0,"channel_total":100.0}),
                              ("77Ga",{"gs":12.0,"m":88.0,"channel_total":100.0})):
            record=find_ground_state(name)
            tokens=V4.tokenize(record["Raw_Decay_Modes"])
            self.assertEqual(len(tokens),1)
            self.assertEqual(V4.parse_state_feeding(tokens[0][2]),expected)

    def test_state_feeding_values_are_absolute_not_percent_of_100(self):
        payload="98.6 3[gs=0,m=98.6]"
        feeding=V4.parse_state_feeding(payload)
        self.assertEqual(feeding,{"gs":0.0,"m":98.6,"channel_total":98.6})
        item={**V4.parse_value("=","98.6 3"),"channel":"IT","outcome":(118,49),
              "operator":"=","state_feeding":feeding}
        split=V4.split_state_feeding(item)
        self.assertEqual(len(split),1)
        self.assertAlmostEqual(split[0]["reported_value"],98.6)
        self.assertAlmostEqual(split[0]["lower"],98.3)
        self.assertAlmostEqual(split[0]["upper"],98.9)

    def test_state_feeding_split_changes_dominant_daughter_state(self):
        base={**V4.parse_value("=","100"),"channel":"B-","outcome":(77,32),
              "class":"primary_beta_or_capture","state_feeding":{"gs":12.0,"m":88.0}}
        split=V4.split_state_feeding(base)
        self.assertEqual([x["reported_value"] for x in split],[12.0,88.0])
        groups=[{"outcome":x["outcome"],"value":x["reported_value"],
                 "lower":x["lower"],"upper":x["upper"],"qualifiers":[x["qualifier"]],
                 "all_have_reported_uncertainty":x["has_reported_uncertainty"],"channel_count":1}
                for x in split]
        self.assertEqual(V4.select_outcome(groups,[]),
                         ("Nominal_PointEstimate","STATE:M:(77, 32)"))

    def test_source_anchor_41si_bound_is_not_a_central_value(self):
        record=find_ground_state("41Si")
        tokens=V4.tokenize(record["Raw_Decay_Modes"])
        branch=next(x for x in tokens if x[0]=="B-n")
        parsed=V4.parse_value(branch[1],branch[2])
        self.assertEqual((parsed["lower"],parsed["upper"]),(55.0,100.0))

    def test_source_anchors_for_heavy_beta_delayed_fission(self):
        for name in ("256Fm","261Rf","262Db","263Db"):
            record=find_ground_state(name)
            channels=[x[0] for x in V4.tokenize(record["Raw_Decay_Modes"])]
            self.assertIn("SF",channels)
            self.assertIn("A",channels)
        self.assertEqual(V4.classify_channel("B-SF"),"delayed_beta_minus")
        self.assertEqual(V4.classify_channel("B+SF"),"delayed_beta_plus")

    def test_nubase_branch_uncertainty_style(self):
        x = V4.parse_value("=", "12.1 23")
        self.assertAlmostEqual(x["uncertainty_minus"], 2.3)
        self.assertAlmostEqual(x["lower"], 9.8)
        self.assertAlmostEqual(x["upper"], 14.4)

    def test_integer_branch_value_keeps_integer_uncertainty_scale(self):
        x = V4.parse_value("=", "20 23")
        self.assertAlmostEqual(x["uncertainty_minus"], 23.0)
        self.assertAlmostEqual(x["lower"], 0.0)
        self.assertAlmostEqual(x["upper"], 43.0)

if __name__ == "__main__":
    unittest.main(verbosity=2)
