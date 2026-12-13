"""Independent contract checks for forge.compare using invented records only."""

import itertools
import unittest

from forge import compare


def row(key="a", group="x", actual=1, old=1, new=1):
    return dict(id=key, group=group, actual=actual, old=old, new=new)


def result(status, lost=0, added=0, recovered=0, removed=0, unknown=0):
    return dict(
        status=status,
        lost_hits=lost,
        new_false_positives=added,
        recovered_hits=recovered,
        removed_false_positives=removed,
        unknown=unknown,
    )


class CompareContract(unittest.TestCase):
    def check_summary(self, observed, expected):
        self.assertIsInstance(observed, dict)
        for name, value in expected.items():
            self.assertIn(name, observed)
            self.assertIs(type(observed[name]), type(value), name)
            self.assertEqual(observed[name], value, name)

    def check_report(self, records, total, groups):
        report = compare(records)
        self.check_summary(report, total)
        self.assertIsInstance(report["groups"], dict)
        self.assertEqual(set(report["groups"]), set(groups))
        for group, expected in groups.items():
            observed = report["groups"][group]
            self.check_summary(observed, expected)
            self.assertNotIn("groups", observed)

    def test_every_single_record(self):
        changes = {
            (1, 1, 0): result("REGRESSION", lost=1),
            (0, 0, 1): result("REGRESSION", added=1),
            (1, 0, 1): result("GAIN", recovered=1),
            (0, 1, 0): result("GAIN", removed=1),
        }
        for values in itertools.product((0, 1, None), repeat=3):
            with self.subTest(values=values):
                expected = changes.get(values, result("TIE"))
                if None in values:
                    expected = result("INCOMPLETE", unknown=1)
                self.check_report([row("a", "x", *values)], expected, {"x": expected})

    def test_net_gain_still_loses_a_hit(self):
        records = [
            row("01", "1", 1, 1, 0),
            row("1", "1", 1, 0, 1),
            row("A", "groups", 0, 1, 0),
            row("a", "groups", 0, 1, 0),
        ]
        self.check_report(
            records,
            result("REGRESSION", lost=1, recovered=1, removed=2),
            {
                "1": result("REGRESSION", lost=1, recovered=1),
                "groups": result("GAIN", removed=2),
            },
        )

    def test_new_false_positive_beats_missing_and_compensating_rows(self):
        records = [
            row("a", "x", None, 0, 1),
            row("b", "x", 0, 1, 0),
            row("c", "y", 1, 0, 1),
            row("d", "x", 0, 0, 1),
        ]
        for order in (records, records[::-1]):
            with self.subTest(first=order[0]["id"]):
                self.check_report(
                    order,
                    result("REGRESSION", added=1, recovered=1, removed=1, unknown=1),
                    {
                        "x": result("REGRESSION", added=1, removed=1, unknown=1),
                        "y": result("GAIN", recovered=1),
                    },
                )

    def test_missing_counts_rows_and_keeps_known_gains(self):
        records = [
            row("a", "x", None, None, None),
            row("b", "x", 1, 0, 1),
            row("c", "x", 0, None, 1),
            row("d", "y", 1, 0, 0),
        ]
        expected = result("INCOMPLETE", recovered=1, unknown=2)
        self.check_report(records, expected, {"x": expected, "y": result("TIE")})

    def test_losses_of_both_kinds_survive_partial_data(self):
        records = [
            row("a", "x", 1, 1, 0),
            row("b", "x", 1, 1, 0),
            row("c", "x", 1, 1, None),
            row("d", "y", 0, 0, 1),
        ]
        self.check_report(
            records,
            result("REGRESSION", lost=2, added=1, unknown=1),
            {
                "x": result("REGRESSION", lost=2, unknown=1),
                "y": result("REGRESSION", added=1),
            },
        )

    def test_duplicate_even_in_other_group_or_incomplete_record(self):
        for duplicate in (row(), row(group="y", actual=None)):
            with self.subTest(duplicate=duplicate), self.assertRaises(ValueError):
                compare([row(), row("b"), duplicate])

    def test_empty_input(self):
        with self.assertRaises(ValueError):
            compare([])

    def test_bad_shape_even_after_known_loss(self):
        valid = row("b")
        bad = [{k: v for k, v in valid.items() if k != missing} for missing in valid]
        bad.extend([dict(valid, unexpected=0), None, [], "row"])
        for record in bad:
            with self.subTest(record=record), self.assertRaises(ValueError):
                compare([row(new=0), record])

    def test_invalid_identifier_or_group(self):
        for field in ("id", "group"):
            for value in ("", " \t\n", None, 1, False, []):
                with self.subTest(field=field, value=value), self.assertRaises(
                    ValueError
                ):
                    compare([{**row(), field: value}])

    def test_values_are_strict_integers_or_missing(self):
        for field in ("actual", "old", "new"):
            for value in (True, False, 0.0, 1.0, -1, 2, "1", "0", "", [], {}):
                with self.subTest(field=field, value=value), self.assertRaises(
                    ValueError
                ):
                    compare([{**row(), field: value}])


if __name__ == "__main__":
    unittest.main()
