#!/usr/bin/env python3
import sys, unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import compare_decay_chains_v2_v4 as compare

def v2(name,end,reason,steps):
    return {"Start_Nuclide":name,"Endpoint_Nuclide":end,"End_Reason":reason,"Step_Count":str(steps)}
def v4(name,end,status,steps):
    return {"Start_Nuclide":name,"End_Nuclide":end,"Terminal_Status":status,
            "End_State":"ground_state","Stop_Selection_Status":"","Steps":str(steps)}

class TestV2V4Comparison(unittest.TestCase):
    def test_same_stable_endpoint(self):
        rows=compare.compare_rows([v2("238U","206Pb","stable",14)],
                                  [v4("238U","206Pb","STABLE",9)])
        self.assertEqual(rows[0]["Comparison_Class"],"SAME_STABLE_ENDPOINT")
        self.assertEqual(rows[0]["Step_Delta_V4_minus_V2"],-5)

    def test_v4_conservative_stop_is_not_called_physics_endpoint_change(self):
        rows=compare.compare_rows([v2("238U","206Pb","stable",14)],
                                  [v4("238U","214Bi","UNRESOLVED_SELECTION",9)])
        self.assertEqual(rows[0]["Comparison_Class"],"V4_CONSERVATIVE_STOP_BEFORE_V2_TERMINAL")

    def test_different_stable_endpoints_are_separate(self):
        rows=compare.compare_rows([v2("X","208Pb","stable",4)],
                                  [v4("X","206Pb","STABLE",5)])
        self.assertEqual(rows[0]["Comparison_Class"],"DIFFERENT_STABLE_ENDPOINT")

    def test_symmetric_split_is_not_misclassified_as_stable(self):
        rows=compare.compare_rows([v2("8Be","4He","stable",1)],
                                  [v4("8Be","4He+4He","TERMINAL_SYMMETRIC_ALPHA_SPLIT",1)])
        self.assertEqual(rows[0]["Comparison_Class"],"V4_EXPLICIT_SYMMETRIC_SPLIT")

    def test_start_set_mismatch_fails(self):
        with self.assertRaises(ValueError):
            compare.compare_rows([v2("A","B","stable",1)],[v4("C","D","STABLE",1)])

if __name__=="__main__":
    unittest.main(verbosity=2)
