import unittest
from copy import deepcopy
from itertools import combinations, product
from random import Random
from demo import scene, DEMOS
from errata import cover, examine, predict, v5
from measure import metrics


def brute(paths, budget):
    pool = set().union(*paths)
    return any(all(set(choice).intersection(p) for p in paths)
               for size in range(budget+1) for choice in combinations(pool, size))


class Logic(unittest.TestCase):
    def test_cover_exhaustive(self):
        # All 32,768 hypergraphs on four origins. Never filter out empty input.
        paths = [{i for i in range(4) if mask & 1 << i} for mask in range(1, 16)]
        for mask in range(1 << len(paths)):
            rows = [p for i, p in enumerate(paths) if mask & 1 << i]
            for k in (1, 2):
                witness = cover(rows, k)
                self.assertEqual(witness is not None, brute(rows, k))
                if witness is not None:
                    self.assertLessEqual(len(witness), k)
                    self.assertTrue(all(p.intersection(witness) for p in rows))

    def test_demos(self):
        want = ["p1", None, None, "p1", None, None, "p1"]
        for (_, groups, answers, _), selected in zip(DEMOS, want, strict=True):
            got = examine(scene(groups, answers))["choices"]
            self.assertEqual(got["errata"], selected)

    def test_no_owner_leakage(self):
        a, b = DEMOS[0], DEMOS[-1]
        self.assertNotEqual(a[-1], b[-1])
        self.assertEqual(scene(*a[1:3]), scene(*b[1:3]))
        self.assertEqual(examine(scene(*a[1:3])), examine(scene(*b[1:3])))

    def test_unknown_rival_denial_and_shared(self):
        for change in [dict(profile="p2", start=None), dict(kind="deny"), dict(subject="t2")]:
            row = scene([1, 2, 3, 4], [1]*4)
            row["case"]["claims"][-1].update(change)
            self.assertIsNone(examine(row)["choices"]["errata"])

    def test_both_sides_exceed_budget(self):
        self.assertIsNone(examine(scene(range(1, 7), [1]*3 + [2]*3))["choices"]["errata"])

    def test_merged_copy_chain(self):
        row = scene([1, 2, 3], [1]*3)
        row["context"]["s1"] = [1, 2, 0, 0] + [0]*8
        row["context"]["s2"] = [1, 2, 3, 4] + [0]*8
        row["context"]["s3"] = [0, 0, 3, 4] + [0]*8
        r = examine(row)
        self.assertEqual(len(r["inferred_merges"]), 2)
        self.assertIsNone(r["choices"]["copy_only"])

    def test_parent_dependency(self):
        row = scene([1, 2, 3], [1]*3, {3: ["s1"]})
        self.assertIsNone(examine(row)["choices"]["errata"])
        row["case"]["sources"][0]["parents"] = ["s3"]
        with self.assertRaises(v5.Invalid):
            examine(row)

    def test_malformed(self):
        for bad in [[True]*12, [1]*11, [25]*12, [1.0]*12]:
            row = scene([1, 2, 3], [1]*3)
            row["context"]["s1"] = bad
            with self.assertRaises(v5.Invalid):
                examine(row)
        for key in ["owner", "family", "expected"]:
            with self.assertRaises(v5.Invalid):
                predict({"c1": dict(scene([1], [1]), **{key: "p1"})})

    def test_permute_and_duplicate(self):
        rng = Random(227)
        for _ in range(200):
            case = scene([rng.randint(1, 6) for _ in range(7)], [1]*5 + [2, 3])
            ref = examine(case)["choices"]
            case["case"]["claims"] += [deepcopy(case["case"]["claims"][0])]
            for name in ["sources", "profiles", "claims"]:
                rng.shuffle(case["case"][name])
            case["context"] = dict(reversed(list(case["context"].items())))
            self.assertEqual(examine(case)["choices"], ref)

    def test_subset_and_distinct(self):
        for groups in product((1, 2, 3), repeat=4):
            row = scene(groups, [1]*4)
            picks = examine(row)["choices"]
            self.assertEqual(picks["errata"] is not None, len(set(groups)) >= 3)
            self.assertEqual(picks["copy_only"] is not None, len(set(groups)) >= 2)

    def test_missing_owner_count(self):
        row = scene([1, 2, 3], [1]*3)
        choices = examine(row)["choices"]
        result = metrics([dict(owner=None, choices=choices)])
        self.assertIsNone(result["arms"]["errata"]["recall_pct"])
        self.assertEqual(result["arms"]["errata"]["false_links"], 1)
        self.assertIsNone(result["arms"]["hold_all"]["precision_pct"])


if __name__ == "__main__":
    unittest.main()
