from switchyard import solve, explain, ask, feasible
from foundry import gold
from itertools import product, combinations


def note(stage, allowed):
    return dict(event="F", kind="record", stage=stage, allowed=allowed, origin="stub")


def case(sep, *n):
    return dict(event="F", work="One fixture", separate=sep, notes=list(n))


if __name__ == "__main__":
    sample = case(True, note("checked", "A"), note("approved", "B"))
    assert solve(sample) == "C"
    assert solve(dict(sample, separate=False)) == "open"
    assert solve(case(True, note("checked", "C"), note("approved", "B"))) == "A"
    assert solve(case(False, dict(note("did", "A"), kind="plan"))) == "open"
    assert solve(case(False, note("did", "A"), note("did", "BC"))) == "conflict"
    assert (
        solve(
            case(False, note("checked", "B"), note("approved", "B"), note("did", "B"))
        )
        == "B"
    )
    assert (
        solve(case(True, note("checked", "B"), note("approved", "B"), note("did", "B")))
        == "conflict"
    )
    assert solve(case(False, note("did", "AB"), note("did", "BC"))) == "B"
    assert (
        explain(sample)["requires_separation"] and len(explain(sample)["evidence"]) == 2
    )
    count = 0
    sets = ["".join(v) for k in (1, 2, 3) for v in combinations("ABC", k)]
    for a, b, c in product(sets, repeat=3):
        for sep in [True, False]:
            o = case(sep, note("did", a), note("checked", b), note("approved", c))
            assert solve(o) == gold(o)
            count += 1
    print(
        "9 targeted controls and", count, "nonempty three-slot configurations passed."
    )
