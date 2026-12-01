import json
import unittest
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

from schema import normalize_snapshot  # noqa: E402
from diff import diff_snapshots, brief_markdown, identical_groups  # noqa: E402

FIXTURES = ROOT / "fixtures"


class DiffTests(unittest.TestCase):
    def setUp(self):
        self.before = json.loads((FIXTURES / "before.json").read_text())
        self.after = json.loads((FIXTURES / "after.json").read_text())

    def test_normalize_rejects_duplicate_uids(self):
        bad = json.loads(json.dumps(self.before))
        bad["neurons"].append(dict(bad["neurons"][0]))
        with self.assertRaises(ValueError):
            normalize_snapshot(bad)

    def test_diff_detects_enter_exit_permit_and_movers(self):
        d = diff_snapshots(self.before, self.after, top=5)
        self.assertEqual(d["entered_uids"], [4, 5])
        self.assertEqual(d["exited_uids"], [1])
        self.assertEqual(d["permit_gained"], [2])
        self.assertEqual(d["permit_lost"], [])
        self.assertEqual(d["counts"]["before"], 4)
        self.assertEqual(d["counts"]["after"], 5)
        self.assertEqual(d["counts"]["validators_after"], 2)
        inc = {row["uid"]: row["incentive_delta"] for row in d["top_incentive_movers"]}
        self.assertAlmostEqual(inc[2], 0.15)
        self.assertAlmostEqual(inc[0], -0.05)

    def test_identical_groups_ignore_all_zero_and_write_a_brief(self):
        d = diff_snapshots(self.before, self.after)
        groups = d["identical_score_groups"]
        self.assertTrue(any(g["uids"] == [3, 4] for g in groups))
        self.assertFalse(any(5 in g["uids"] for g in groups))
        md = brief_markdown(d)
        self.assertIn("netuid 1", md)
        self.assertIn("not proof of weight-copying", md)
        self.assertIn("uid 2", md)


if __name__ == "__main__":
    unittest.main()
