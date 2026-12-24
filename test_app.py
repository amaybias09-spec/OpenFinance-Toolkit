"""Streamlit smoke tests for every page; run after installing requirements."""
import unittest
from pathlib import Path
from streamlit.testing.v1 import AppTest


class TestApp(unittest.TestCase):
    def test_every_workspace(self):
        app = Path(__file__).with_name("app.py")
        at = AppTest.from_file(str(app), default_timeout=30).run()
        for page in ["Loan calculator", "Lease accounting", "Refundable deposit",
                     "Reconciliation", "Financial ratios"]:
            with self.subTest(page=page):
                at.sidebar.radio[0].set_value(page).run()
                self.assertFalse(at.exception)
                self.assertFalse(at.error)
                self.assertGreaterEqual(len(at.dataframe), 1)
