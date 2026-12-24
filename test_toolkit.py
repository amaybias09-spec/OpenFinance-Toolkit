"""Run: python -m unittest -v"""
import io
import math
import unittest
from pathlib import Path
import pandas as pd
from loan_calculator import loan_schedule, monthly_rate
from lease_accounting import lease_schedule, refundable_deposit
from reconciliation import read_table, reconcile, excel_bytes
from financial_ratios import ratios, FIELDS

ROOT = Path(__file__).resolve().parent


class TestLoan(unittest.TestCase):
    def test_known_emi(self):
        r = loan_schedule(100000, 12, 12)
        self.assertAlmostEqual(r["emi"], 8884.87886783417, places=6)
        self.assertAlmostEqual(r["schedule"].principal.sum(), 100000, places=6)
        self.assertAlmostEqual(r["total_payment"], 100000 + r["total_interest"])
        self.assertEqual(r["schedule"].closing.iloc[-1], 0)

    def test_zero_rate(self):
        self.assertEqual(loan_schedule(12000,0,12)["emi"],1000)

    def test_prepayment(self):
        a,b=loan_schedule(100000,12,24),loan_schedule(100000,12,24,extra=1000)
        self.assertLess(b["months_paid"],a["months_paid"])
        self.assertLess(b["total_interest"],a["total_interest"])

    def test_effective(self):
        self.assertAlmostEqual((1+monthly_rate(12,"effective"))**12,1.12)

    def test_invalid(self):
        for p,r,n in [(0,1,12),(100,-1,12),(100,1,0),(math.inf,1,12)]:
            with self.assertRaises(ValueError):
                loan_schedule(p,r,n)


class TestLease(unittest.TestCase):
    def test_pv_arrears(self):
        r=lease_schedule(1000,12,12)
        expected=sum(1000/1.01**t for t in range(1,13))
        self.assertAlmostEqual(r["initial_liability"],expected)
        df=r["schedule"]
        self.assertAlmostEqual(df.principal_reduction.sum(),expected)
        self.assertAlmostEqual(df.closing_liability.iloc[-1],0)
        self.assertAlmostEqual(df.depreciation.sum(),r["initial_rou"])
        self.assertEqual(df.closing_rou.iloc[-1],0)

    def test_advance(self):
        r=lease_schedule(1000,12,12,timing="advance")
        self.assertAlmostEqual(r["initial_liability"],sum(1000/1.01**t for t in range(1,12)))
        self.assertAlmostEqual(r["initial_rou"],r["initial_liability"]+1000)
        self.assertAlmostEqual(r["schedule"].payment.sum(),11000)
        self.assertAlmostEqual(r["schedule"].closing_liability.iloc[-1],0)

    def test_escalation_and_rou(self):
        r=lease_schedule(1000,24,0,escalation_pct=10,direct_costs=50,restoration_pv=150,incentives=100)
        self.assertAlmostEqual(r["initial_liability"],25200)
        self.assertAlmostEqual(r["initial_rou"],25300)
        self.assertAlmostEqual(r["schedule"].payment.iloc[12],1100)

    def test_single_advance(self):
        r=lease_schedule(1000,1,12,timing="advance")
        self.assertEqual(r["initial_liability"],0)
        self.assertEqual(r["initial_rou"],1000)

    def test_deposit(self):
        r=refundable_deposit(1120,12,12,"effective")
        self.assertAlmostEqual(r["initial_fair_value"],1000)
        self.assertAlmostEqual(r["schedule"].interest_income.sum(),120)
        self.assertEqual(r["schedule"].closing_before_refund.iloc[-1],1120)


class TestReconciliation(unittest.TestCase):
    def test_sample(self):
        a=read_table(ROOT/"sample_ledger.csv")
        b=read_table(ROOT/"sample_bank.csv")
        r=reconcile(a,b).set_index("reference")
        self.assertEqual(r.loc["INV-001","status"],"Matched")
        self.assertEqual(r.loc["INV-002","status"],"Amount mismatch")
        self.assertEqual(r.loc["INV-004","status"],"Only left")
        self.assertEqual(r.loc["INV-005","status"],"Review duplicate")
        self.assertEqual(r.loc["INV-006","status"],"Only right")
        self.assertAlmostEqual(r.difference.sum(),-399)
        self.assertEqual(r.loc["INV-005","left_rows"],2)

    def test_excel_roundtrip(self):
        data=pd.DataFrame({"reference":["001","002"],"amount":[100,105]})
        raw=excel_bytes({"Input":data})
        result=read_table(io.BytesIO(raw),"test.xlsx")
        self.assertEqual(result.reference.tolist(),["001","002"])
        self.assertTrue((reconcile(data,result).status=="Matched").all())

    def test_invalid_amount(self):
        bad=pd.DataFrame({"reference":["1"],"amount":["no"]})
        with self.assertRaises(ValueError):
            reconcile(bad,bad)

    def test_formula_safety(self):
        from openpyxl import load_workbook
        data=pd.DataFrame({"reference":["=2+2"],"amount":[1]})
        wb=load_workbook(io.BytesIO(excel_bytes({"Data":data})))
        self.assertNotEqual(wb.active["A2"].data_type,"f")

    def test_blank_key(self):
        bad=pd.DataFrame({"reference":[" "],"amount":[0]})
        with self.assertRaises(ValueError):
            reconcile(bad,bad)

    def test_tolerance(self):
        a=pd.DataFrame({"reference":["x"],"amount":[100.01]})
        b=pd.DataFrame({"reference":["x"],"amount":[100]})
        self.assertEqual(reconcile(a,b).status.iloc[0],"Matched")


class TestRatios(unittest.TestCase):
    def test_known_values(self):
        r=ratios(FIELDS)
        self.assertAlmostEqual(r["Gross margin (%)"],40)
        self.assertAlmostEqual(r["Current ratio (x)"],2)
        self.assertAlmostEqual(r["Quick ratio (x)"],1.5)
        self.assertAlmostEqual(r["Interest coverage (x)"],6)
        self.assertAlmostEqual(r["ROA (%)"],110000/850000*100)

    def test_undefined(self):
        self.assertIsNone(ratios(dict(FIELDS,current_liabilities=0))["Current ratio (x)"])
        self.assertIsNone(ratios(dict(FIELDS,equity=-1))["Debt/equity (x)"])


if __name__=="__main__":
    unittest.main()
