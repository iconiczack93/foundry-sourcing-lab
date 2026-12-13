"""Post-test receipt perturbations. Do not use generated labels to evaluate a person."""

from collections import Counter
import json
from switchyard import solve, STAGES
from foundry import generate


def keys(o):
    return sorted(
        {
            n["origin"]
            for n in o["notes"]
            if n["kind"] == "record" and n["event"] == o["event"]
        }
    )


def fragile(o, by_copy=False):
    answer = solve(o)
    if answer not in ("A", "B", "C"):
        return None
    if by_copy:
        notes = o["notes"]
        return any(
            solve(dict(o, notes=notes[:i] + notes[i + 1 :])) != answer
            for i in range(len(notes))
        )
    return any(
        solve(dict(o, notes=[n for n in o["notes"] if n["origin"] != k])) != answer
        for k in keys(o)
    )


def replay():
    c = Counter(
        clean_warnings=0,
        failed_warnings=0,
        copy_misses=0,
        correct=0,
        open=0,
        conflict=0,
        wrong=0,
    )
    example = None
    for rec, team in generate(500, 2000):
        o = rec["input"]
        if solve(o) != team[0]:
            continue
        c["changed"] += 1
        c["clean_warnings"] += int(fragile(o))
        chosen = keys(o)[0]

        def corrupt(n):
            if n["origin"] != chosen:
                return n
            actual = team[STAGES.index(n["stage"])]
            return dict(n, allowed={"A": "B", "B": "C", "C": "A"}[actual])

        bad = dict(o, notes=[corrupt(n) for n in o["notes"]])
        verdict = solve(bad)
        if verdict in ("open", "conflict"):
            c[verdict] += 1
        elif verdict == team[0]:
            c["correct"] += 1
        else:
            c["wrong"] += 1
            c["failed_warnings"] += int(not fragile(bad))
            c["copy_misses"] += int(not fragile(bad, True))
            if not fragile(bad, True) and example is None:
                example = dict(order=bad, real=team[0], wrong=verdict, origin=chosen)
    assert (
        c["changed"] == 2364
        and sum(c[k] for k in ["correct", "wrong", "open", "conflict"]) == 2364
    )
    return dict(counts=dict(c), example=example)


if __name__ == "__main__":
    print(json.dumps(replay(), indent=2))
