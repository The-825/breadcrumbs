"""The money workbooks the site links to must open safely and give right answers."""
import subprocess
import sys
import unittest
from pathlib import Path

CHECKER = Path(__file__).resolve().parents[1] / "templates/money-toolkit/check_workbooks.py"


class MoneyWorkbooks(unittest.TestCase):
    def test_every_shipped_workbook_passes_and_a_wrong_answer_fails(self):
        done = subprocess.run([sys.executable, str(CHECKER), "--selftest"], capture_output=True, text=True, timeout=120)
        self.assertEqual(0, done.returncode, done.stdout + done.stderr)


if __name__ == "__main__":
    unittest.main()
