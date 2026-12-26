import os
import subprocess
import unittest

from tools import session_toolkit as adapter


def history():
    rows = []
    for stage in range(1, 7):
        for route in ("steady", "risk", "safe"):
            for level in ("easy", "normal", "hard"):
                item = dict(stage=stage, route=route, ai_difficulty=level)
                rows.append(dict(item, result="victory"))
                if stage % 2:
                    rows.append(dict(item, result="defeat"))
    rows.extend([None, {}, dict(rows[0], stage=True), dict(rows[0], result="abandon"),
                 dict(rows[0], stage=7), dict(rows[0], route="other"), dict(rows[0], ai_difficulty=42)])
    return {"campaign_balance_history": rows}


class Sessions(unittest.TestCase):
    def test_synthetic_reference(self):
        groups = adapter.summarise_played_sessions(history())
        self.assertEqual(len(groups), 54)
        self.assertEqual(sum(row["observed_encounters"] for row in groups), 81)
        self.assertEqual(sum(row["victories"] for row in groups), 54)

    def test_explicit_access(self):
        with self.assertRaises((OSError, subprocess.CalledProcessError)):
            adapter.load_audit(__file__)

    @unittest.skipUnless(os.getenv("AGENT_TOOLKIT_DIR"), "local toolkit needed")
    def test_exact_parity(self):
        audit = adapter.load_audit(os.environ["AGENT_TOOLKIT_DIR"])
        self.assertEqual(len(adapter.compare(history(), audit)), 54)
        for meta in ({}, {"campaign_balance_history": []}):
            self.assertEqual(adapter.compare(meta, audit), [])
        bad = {"campaign_balance_history": {}}
        with self.assertRaises(ValueError):
            adapter.summarise_played_sessions(bad)
        with self.assertRaises(ValueError):
            audit.summarise_played_sessions(bad, adapter.PROFILE)
