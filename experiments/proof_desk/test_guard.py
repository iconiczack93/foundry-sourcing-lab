import unittest
from copy import deepcopy
from random import Random
from demo import scene
from guard import assess


class Safety(unittest.TestCase):
    def test_no_new_selection(self):
        rng = Random(820)
        held = selected = reviews = 0
        for _ in range(512):
            n = rng.randint(1, 8)
            owners = [1]*n
            if rng.choice((True, False)):
                owners[-1] = 2
            row = scene([rng.randint(1, 4) for _ in range(n)], owners)
            result = assess(row)
            before = result["choices"]["namesakes"]
            after = result["choices"]["guard"]
            self.assertIn(after, (None, before))
            held += before is None
            selected += after is not None
            reviews += result["action"] == "review"
        self.assertTrue(min(held, selected, reviews) > 0)

    def test_reordered_inputs(self):
        row = scene([1, 2, 1], [1]*3)
        result = assess(row)
        for k in ["claims", "profiles", "sources"]:
            row["case"][k].reverse()
        self.assertEqual(assess(row), result)
        self.assertEqual(result["action"], "review")
        self.assertEqual(result["pairs"][0]["shared_slots"], [1, 2])

    def test_dependency_and_no_double_penalty(self):
        row = scene([1, 1, 3], [1]*3, {2: ["s1"]})
        self.assertEqual(assess(row)["action"], "keep")
        row["case"]["sources"][1]["parents"] = []
        self.assertEqual(assess(row)["action"], "review")

    def test_less_than_majority(self):
        row = scene([1, 1], [1, 1])
        row["context"]["s1"] = [1, 1, 3, 4] + [0]*8
        self.assertEqual(assess(row)["action"], "keep")
        row["context"]["s1"][3] = None
        self.assertEqual(assess(row)["action"], "review")

    def test_irrelevant_bridge(self):
        row = scene([1, 2, 3], [1]*3)
        row["context"]["s1"] = [1, 1, 1, 0, 0] + [0]*7
        row["context"]["s2"] = [0, 0, 1, 2, 2] + [0]*7
        row["context"]["s3"] = [1, 1, 1, 2, 2] + [0]*7
        row["case"]["claims"][-1]["kind"] = "mention"
        self.assertEqual(assess(row)["action"], "keep")
        row["case"]["claims"][-1]["kind"] = "card"
        self.assertEqual(assess(row)["action"], "review")

    def test_no_cross_case_influence(self):
        a = scene([1, 2, 3], [1]*3)
        original = deepcopy(a)
        result = assess(a)
        assess(scene([1, 1, 1], [2]*3))
        self.assertEqual(assess(a), result)
        self.assertEqual(a, original)
