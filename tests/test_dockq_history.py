"""Keep the release chart tied to the reference panel and its uncertainty."""
import unittest
from unittest.mock import patch

from benchmarks import dockq_history as history


class TestDockQHistory(unittest.TestCase):
    def test_all_sources_and_trials(self):
        data = history.history(check=True)
        measured = {(r["commit"], r["precision_bits"], r["setting"]): r for r in data}
        self.assertEqual(len(measured), len(data))
        for tag, bits in [("C407", 8), ("C413", 16)]:
            for setting in ("dense", "--spatt"):
                row = measured[tag, bits, setting]
                self.assertEqual(row["kind"], "release")
                self.assertEqual(row["matched"], 774 if tag == "C407" else 792)
                self.assertEqual(row["judged"], 792)
        for bits, setting in [(8, "dense"), (8, "--spatt CX4"), (16, "--spatt, late off")]:
            self.assertEqual(measured["C417", bits, setting]["kind"], "trial")
        late = measured["C417", 16, "--spatt, late off"]
        self.assertTrue(late["mean_clears"])
        self.assertFalse(late["share_clears"])

    def test_changed_stock_winner_is_rejected(self):
        read = history.read

        def wrong_score(path):
            rows = read(path)
            if path.name == "scores.csv":
                r = next(r for r in rows if r["build"] == "stock")
                r["winner"] = str((int(r["winner"]) + 1) % 5)
            return rows

        with patch.object(history, "read", wrong_score), self.assertRaisesRegex(ValueError, "stock ranking"):
            history.stock_reference()

    def test_incomplete_candidates_stay_off_the_chart(self):
        tag, bits, kind, setting, row, source = next(history.recent())
        row["judged"] = "132"
        with patch.object(history, "recent", return_value=[(tag, bits, kind, setting, row, source)]):
            with self.assertRaisesRegex(ValueError, "all six seeds"):
                history.history(check=True)
