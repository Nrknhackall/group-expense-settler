import unittest
import json
import subprocess
import sys
import tempfile
from pathlib import Path
from group_expense_settler import settle

class SettlementTests(unittest.TestCase):
    def test_collections_and_expense_entries_require_expected_shapes(self):
        with self.assertRaisesRegex(ValueError,"participants must be a list"):
            settle("AB",[])
        with self.assertRaisesRegex(ValueError,"expenses must be a list"):
            settle(["A"],"bad")
        with self.assertRaisesRegex(ValueError,"expense 1 must be an object"):
            settle(["A"],[None])

    def test_cli_reports_invalid_collection_shapes_as_json(self):
        script=Path(__file__).parents[1]/"group_expense_settler.py"
        cases=(
            ({"participants":"AB","expenses":[]},"participants must be a list"),
            ({"participants":["A"],"expenses":"bad"},"expenses must be a list"),
        )
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/"input.json"
            for payload,expected_error in cases:
                with self.subTest(expected_error=expected_error):
                    path.write_text(json.dumps(payload),encoding="utf-8")
                    result=subprocess.run([sys.executable,str(script),str(path)],capture_output=True,text=True,check=False)
                    self.assertEqual(result.returncode,2)
                    self.assertEqual(result.stderr,"")
                    self.assertEqual(json.loads(result.stdout),{"ok":False,"error":expected_error})

    def test_two_people_settle(self):
        r=settle(["A","B"],[{"paid_by":"A","amount":"20.00"}])
        self.assertEqual(r["transfers"],[{"from":"B","to":"A","amount":"10.00"}])
    def test_multiple_expenses_and_people(self):
        r=settle(["A","B","C"],[{"paid_by":"A","amount":"30"},{"paid_by":"B","amount":"15"}])
        self.assertEqual(r["total"],"45.00"); self.assertEqual(r["transfers"],[{"from":"C","to":"A","amount":"15.00"}])
    def test_already_balanced(self): self.assertEqual(settle(["A","B"],[{"paid_by":"A","amount":"10"},{"paid_by":"B","amount":"10"}])["transfers"],[])
    def test_remainder_cent_allocated_deterministically(self):
        r=settle(["A","B","C"],[{"paid_by":"A","amount":"0.01"}])
        self.assertEqual(r["assigned_share_cents"],{"A":1,"B":0,"C":0})
        self.assertEqual(r["balances"],{"A":"0.00","B":"0.00","C":"0.00"})
    def test_unknown_payer_rejected(self):
        with self.assertRaisesRegex(ValueError,"unknown payer"): settle(["A"],[{"paid_by":"X","amount":1}])
    def test_duplicate_participant_rejected_case_insensitive(self):
        with self.assertRaises(ValueError): settle(["A","a"],[])
    def test_sub_cent_amount_rejected(self):
        with self.assertRaisesRegex(ValueError,"two decimal"): settle(["A"],[{"paid_by":"A","amount":"1.001"}])
    def test_negative_amount_rejected(self):
        with self.assertRaises(ValueError): settle(["A"],[{"paid_by":"A","amount":-1}])
    def test_empty_participants_rejected(self):
        with self.assertRaises(ValueError): settle([],[])
    def test_zero_amount_safe(self): self.assertEqual(settle(["A","B"],[{"paid_by":"A","amount":0}])["transfers"],[])

if __name__ == "__main__": unittest.main()
