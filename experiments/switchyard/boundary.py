"""Fourth Crew. Post-test sensitivity to one hidden contributor."""

from foundry import generate
from itertools import product
import json, collections
from pathlib import Path


def additional(o):
    slots = {s: set("ABCD") for s in ("did", "checked", "approved")}
    direct = False
    for n in o["notes"]:
        if n["event"] != o["event"] or n["kind"] != "record":
            continue
        slot = slots[n["stage"]]
        shortlist = set(n["allowed"])
        if len(shortlist) > 1:
            shortlist.add("D")
        elif n["stage"] == "did":
            direct = True
        slot.intersection_update(shortlist)
    w = {
        a
        for a, b, c in product(*slots.values())
        if not o["separate"] or len({a, b, c}) == 3
    }
    return ("conflict" if not w else next(iter(w)) if len(w) == 1 else "open"), direct


def audit():
    tot = collections.defaultdict(collections.Counter)
    test = json.loads(Path("trial/test-rows.json").read_text())
    assert len(test) == 6000
    for r, (case, latent) in zip(test, generate(500, 2000)):
        assert case["id"] == r["id"]
        x, direct = additional(case["input"])
        old = r["linked"]
        group = (
            old
            if old in ("open", "conflict")
            else (
                "gained"
                if r["direct"] != old
                else "explicit" if direct else "intersected"
            )
        )
        tot[group]["n"] += 1
        tot[group]["unchanged" if x == old else x] += 1
    assert tot["explicit"]["unchanged"] == tot["explicit"]["n"]
    assert (
        tot["gained"]["n"] == 637
        and tot["explicit"]["n"] + tot["intersected"]["n"] == 1727
    )
    return tot


if __name__ == "__main__":
    print(json.dumps(audit(), indent=2))
