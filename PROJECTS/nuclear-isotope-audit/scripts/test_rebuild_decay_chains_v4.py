#!/usr/bin/env python3
import sys, unittest
from pathlib import Path
SCRIPT_DIR=Path(__file__).resolve().parent
sys.path.insert(0,str(SCRIPT_DIR))
import rebuild_decay_chains_v4 as chains

ROOT=SCRIPT_DIR.parent
SOURCE=ROOT/"data/raw/nubase_4.mas20.txt"

def records_all():
    result=[]
    for line_no,line in enumerate(SOURCE.read_text(encoding="utf-8").splitlines(),1):
        r=chains.fixed_record_all(line,line_no)
        if r: result.append(r)
    return result

def active_isomers():
    result={}
    for r in records_all():
        if r["Isomer_Index"]>0 and (r["Half_Life"] or r["Raw_Decay_Modes"]):
            result.setdefault((r["A"],r["Z"]),[]).append(r)
    return result

def find_isomer(a,z,idx):
    return next(r for r in records_all() if (r["A"],r["Z"],r["Isomer_Index"])==(a,z,idx))

class TestV4DecayChains(unittest.TestCase):
    def test_fixed_record_all_preserves_isomer_index(self):
        r=find_isomer(77,32,1)
        self.assertEqual(r["Isomer_Index"],1)
        self.assertEqual(r["Node"],"77Ge#i1")

    def test_ground_state_m_feed_maps_to_unique_isomer(self):
        iso=active_isomers()
        node,error=chains.state_outcome_to_node("STATE:M:(24, 11)",24,11,iso)
        self.assertIsNone(error)
        self.assertEqual(node,(24,11,1))

    def test_24na_isomer_it_is_not_assumed_dominant_over_approximate_beta(self):
        iso=active_isomers()
        r=find_isomer(24,11,1)
        selection=chains.build_isomer_selection(r,iso)
        self.assertEqual(selection["Selection_Status"],"Unresolved_Approximate_Competition")
        self.assertEqual(selection["Selected_Outcome"],"")
        groups=__import__("json").loads(selection["Candidate_Outcomes_JSON"])
        self.assertIn("STATE:GS:(24, 11)",[x["outcome"] for x in groups])

    def test_77ge_isomer_beta_branch_dominates_internal_transition(self):
        iso=active_isomers()
        r=find_isomer(77,32,1)
        selection=chains.build_isomer_selection(r,iso)
        self.assertEqual(selection["Selection_Status"],"Resolved_1sigma")
        self.assertEqual(selection["Selected_Outcome"],"(77, 33)")

    def test_8be_symmetric_alpha_split_is_terminal_not_single_daughter(self):
        node,error=chains.state_outcome_to_node("TERMINAL:SYMMETRIC_ALPHA_SPLIT",8,4,active_isomers())
        self.assertIsNone(node)
        self.assertEqual(error,"TERMINAL_SYMMETRIC_ALPHA_SPLIT")

    def test_isomer_state_target_ambiguity_is_not_guessed(self):
        iso={(90,41):[
            {"A":90,"Z":41,"Isomer_Index":1},
            {"A":90,"Z":41,"Isomer_Index":2},
            {"A":90,"Z":41,"Isomer_Index":4},
        ]}
        node,error=chains.state_outcome_to_node("STATE:M:(90, 41)",90,41,iso)
        self.assertIsNone(node)
        self.assertEqual(error,"ISOMER_MAPPING_AMBIGUOUS")

    def test_it_without_bracket_requires_unique_active_isomer(self):
        iso=active_isomers()
        r=find_isomer(77,32,1)
        selection=chains.build_isomer_selection(r,iso)
        groups=__import__("json").loads(selection["Candidate_Outcomes_JSON"])
        it=next(x for x in groups if x["channels"]==["IT"])
        self.assertEqual(it["outcome"],"STATE:GS:(77, 32)")

if __name__=="__main__":
    unittest.main(verbosity=2)
