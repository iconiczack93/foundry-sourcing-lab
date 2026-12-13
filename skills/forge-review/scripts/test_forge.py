"""Regression checks for the review procedure. All records are invented."""

from itertools import combinations, product
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
import forge as f


def packet():
    def arm(name, predictions):
        return {
            "reader": "one",
            "target": "first",
            "cohort": "A",
            "method": name,
            "items": [
                dict(
                    id="r" + str(i),
                    group="g" + str(i % 2),
                    actual=int(i < 2),
                    prediction=pred,
                )
                for i, pred in enumerate(predictions)
            ],
        }

    return {"old": arm("original", [1, 0, 0, 1]), "new": arm("proposal", [0, 1, 0, 0])}


class Safety(unittest.TestCase):
    def test_net_win_hides_loss(self):
        p = packet()
        p["new"]["items"].reverse()
        result = f.paired(p)
        self.assertEqual(
            (result["lost_hits"], result["recovered_hits"], result["status"]),
            (1, 1, "REGRESSION"),
        )
        self.assertEqual(result["groups"]["g0"]["lost_hits"], 1)
        self.assertEqual(result["groups"]["g1"]["removed_false_positives"], 1)

    def test_trap_with_two_readers(self):
        for label in ("reader", "target", "cohort"):
            p = packet()
            p["new"][label] = "other"
            with self.assertRaisesRegex(ValueError, "Different " + label):
                f.paired(p)

    def test_same_method(self):
        p = packet()
        p["new"]["method"] = "original"
        with self.assertRaises(ValueError):
            f.paired(p)

    def test_joint_integrity(self):
        for key, value in [
            ("id", "r1"),
            ("id", "missing"),
            ("group", "other"),
            ("actual", 0),
            ("actual", True),
        ]:
            p = packet()
            p["new"]["items"][0][key] = value
            with self.assertRaises(ValueError):
                f.paired(p)

    def test_missing_reference(self):
        p = packet()
        for side in p.values():
            side["items"][0]["actual"] = None
        r = f.paired(p)
        self.assertEqual(
            (r["status"], r["positives"], r["unknown"]), ("INCOMPLETE", 1, 1)
        )

    def test_aggregate_bounds_exhaustive(self):
        for n in range(1, 8):
            u = range(n)

            def subsets(size):
                return [set(x) for x in combinations(u, size)]

            for a, b in product(range(n + 1), repeat=2):
                observed = [len(x - y) for x in subsets(a) for y in subsets(b)]
                expected = [min(observed), max(observed)]
                self.assertEqual(f.bounds(n, n, a, b, 0, 0)["lost_hits"], expected)
                self.assertEqual(
                    f.bounds(n, 0, 0, 0, b, a)["new_false_positives"], expected
                )

    def test_impossible_counts(self):
        for bad in [
            (0, 0, 0, 0, 0, 0),
            (2, 3, 0, 0, 0, 0),
            (2, 1, 2, 0, 0, 0),
            (2, 1, 0, 0, 0, 2),
            (2, 1, 0, 0, 0, -1),
            (2, 1, 0, 0, 0, False),
        ]:
            with self.assertRaises(ValueError):
                f.bounds(*bad)

    def test_duplicates(self):
        with self.assertRaises(ValueError):
            json.loads('{"x":1,"x":2}', object_pairs_hook=f.strict_object)

    def test_count_sections_once(self):
        log = "## Mistake log\n### First\n- x <!-- forge:credit -->\n- y <!-- forge:credit,scope -->\n### Next\n- y <!-- forge:credit -->"
        s = f.scan(log)
        self.assertEqual((s["distinct_sections"], s["repeated"]), (2, ["credit"]))
        self.assertEqual(s["sections_per_risk"]["credit"], 2)
        self.assertNotIn("First", str(s))

    def test_missing_or_bad_tags(self):
        for log in (
            "### X\n<!-- forge:credit -->",
            "## Mistake log\n### X\n<!-- forge:typo -->",
            "## Mistake log\n### X\n<!-- forge:credit/ -->",
        ):
            with self.assertRaises(ValueError):
                f.scan(log)

    def test_note_stales(self):
        with TemporaryDirectory() as d:
            doc = Path(d) / "note.md"
            doc.write_text("v1")
            p = Path(d) / "pair.json"
            p.write_text(json.dumps(packet()))
            note = dict(
                basis="fresh",
                risk="comparison",
                claim="more correct",
                alternative="different reader",
                challenge="swap label",
                prediction="blocked",
                observation="blocked",
                result="held",
                limitation="four examples",
                artifact_sha256=f.digest(doc),
            )
            self.assertEqual(
                f.review(note, doc)["action"], "LIMIT CLAIM TO TESTED SCOPE"
            )
            note["comparison_sha256"] = f.digest(p)
            self.assertEqual(f.review(note, doc, p)["action"], "INVESTIGATE")
            doc.write_text("v2")
            with self.assertRaises(ValueError):
                f.review(note, doc, p)
            doc.write_text("v1")
            p.write_text("{}")
            with self.assertRaises(ValueError):
                f.review(note, doc, p)

    def test_no_silent_approval(self):
        with TemporaryDirectory() as d:
            doc = Path(d) / "file"
            doc.write_text("demo")
            note = dict(
                basis="replay",
                risk="coverage",
                claim="coverage improved",
                alternative="duplicated event",
                challenge="join by event",
                prediction="one event",
                observation="one event",
                result="failed",
                limitation="partial archive",
                artifact_sha256=f.digest(doc),
            )
            self.assertEqual(f.review(note, doc)["action"], "INVESTIGATE")
            note["result"] = "unresolved"
            self.assertEqual(f.review(note, doc)["action"], "UNRESOLVED")
            for missing in note:
                with self.assertRaises(ValueError):
                    f.review({**note, missing: " "}, doc)


if __name__ == "__main__":
    unittest.main()
