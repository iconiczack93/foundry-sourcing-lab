"""Switchyard v1. Inference over closed, structured, fictional work orders only."""

from itertools import product, combinations
from collections import defaultdict
import json, argparse
from pathlib import Path

CREWS = "ABC"
STAGES = ("did", "checked", "approved")
METHODS = ("direct", "always", "linked")


def evidence(order):
    if type(order.get("separate")) is not bool or not order.get("event"):
        raise ValueError("Require an order ID and explicit Boolean separation status")
    if not isinstance(order.get("notes"), list):
        raise ValueError("Missing notes list")
    slots = [set(CREWS) for _ in STAGES]
    for n in order["notes"]:
        if (
            n["kind"] not in ("record", "plan", "publicity")
            or n["stage"] not in STAGES
            or not n["allowed"]
            or set(n["allowed"]) - set(CREWS)
        ):
            raise ValueError("Invalid claim")
        if n["kind"] == "record" and n["event"] == order["event"]:
            slots[STAGES.index(n["stage"])].intersection_update(n["allowed"])
    return slots


def feasible(order, method="linked"):
    if method not in METHODS:
        raise ValueError("Unknown method")
    distinct = method == "always" or (method == "linked" and order["separate"])
    return sorted(
        "".join(row)
        for row in product(*evidence(order))
        if not distinct or len(set(row)) == 3
    )


def verdict(worlds):
    crews = sorted({w[0] for w in worlds})
    if not crews:
        return "conflict"
    return crews[0] if len(crews) == 1 else "open"


def solve(order, method="linked"):
    return verdict(feasible(order, method))


def ask(worlds):
    """Minimize the worst number of possible performers. Ties favor approval."""
    if verdict(worlds) != "open":
        return None

    def worst(i):
        buckets = defaultdict(set)
        for w in worlds:
            buckets[w[i]].add(w[0])
        return max(map(len, buckets.values()))

    return min((2, 1), key=worst)


def explain(order):
    worlds = feasible(order)
    label = verdict(worlds)
    effective = [
        n
        for n in order["notes"]
        if n["kind"] == "record" and n["event"] == order["event"]
    ]
    # Irreducible receipt set for a decisive inference or contradiction.
    subset = list(effective)
    if label != "open":
        for n in effective:
            rest = subset.copy()
            rest.remove(n)
            if solve(dict(order, notes=rest)) == label:
                subset = rest
    q = ask(worlds)
    return dict(
        answer=label,
        direct=solve(order, "direct"),
        forced=solve(order, "always"),
        feasible=worlds,
        roles=list(STAGES),
        evidence=subset,
        requires_separation=order["separate"]
        and solve(dict(order, separate=False)) != label,
        next_receipt=STAGES[q] if q else None,
    )


def search(records, work="", crew=None, answer=None):
    for rec in records:
        x = rec["input"]
        if work.casefold() not in x["work"].casefold():
            continue
        y = explain(x)
        if answer and y["answer"] != answer:
            continue
        if crew and y["answer"] != crew:
            continue
        yield dict(id=rec["id"], event=x["event"], work=x["work"], **y)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("path", type=Path)
    p.add_argument("--work", default="")
    p.add_argument("--crew", choices=list(CREWS))
    p.add_argument("--answer", choices=["open", "conflict", "A", "B", "C"])
    p.add_argument("--limit", type=int, default=5)
    a = p.parse_args()
    from itertools import islice

    print(
        json.dumps(
            list(
                islice(
                    search(json.loads(a.path.read_text()), a.work, a.crew, a.answer),
                    a.limit,
                )
            ),
            indent=2,
        )
    )
