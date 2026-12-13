"""Offline checks for challenge selection and limits on conclusions."""

import hashlib
import json
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
import forge as f
from test_forge import packet


class Dispatch(unittest.TestCase):
    def test_different_counterexamples(self):
        self.assertEqual(set(f.CONTROLS), set(f.TESTS))
        self.assertEqual(len(set(f.CONTROLS.values())), len(f.TESTS))
        for t in f.TESTS:
            self.assertTrue(all(f.challenge(t).values()))

    def test_lookback_scope(self):
        text = "## Mistake log\n### B\n- 1 <!-- forge:continuity -->\n## Other\n### C\n- 2 <!-- forge:continuity -->"
        report = f.scan(text, ["continuity"])
        self.assertEqual(report["next_checks"][0]["recent_log_lines"], [3])
        self.assertEqual(report["repeated"], [])

    def test_fresh_missing_class(self):
        with TemporaryDirectory() as d:
            x = Path(d) / "input.json"
            artifact = Path(d) / "summary.md"
            artifact.write_text("The intervention corrected a miss.")
            p = packet()
            p["new"]["items"][0]["prediction"] = 1
            note = dict(
                risk="comparison",
                basis="fresh",
                result="held",
                claim="more correct",
                alternative="different reader",
                challenge="swap label",
                prediction="blocked",
                observation="blocked",
                limitation="small sample",
                artifact_sha256=hashlib.sha256(artifact.read_bytes()).hexdigest(),
            )

            def check():
                x.write_text(json.dumps(p))
                note["comparison_sha256"] = f.digest(x)
                return f.review(note, artifact, x)["action"]

            self.assertEqual(check(), "CHECK AGAINST ORIGINAL SUCCESS CRITERIA")
            for arm in p.values():
                arm["items"][0]["group"] = "no negatives"
            self.assertEqual(check(), "LIMIT CLAIM TO TESTED SCOPE")


if __name__ == "__main__":
    unittest.main()
