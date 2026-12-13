"""Local Switchyard audit. Run python3 -B counterexample.py. No trial solver or key imports."""

import ast
import hashlib
import itertools
import json
import random
from collections import Counter
from pathlib import Path

root = Path(__file__).resolve().parents[1]
stages = ("did", "checked", "approved")
abc = "ABC"

# Load just the fixture producer and task names. Supply the stage order independently.
source = ast.parse((root / "foundry.py").read_text())
source.body = [
    node
    for node in source.body
    if (isinstance(node, ast.Assign) and node.targets[0].id == "areas")
    or (isinstance(node, ast.FunctionDef) and node.name == "generate")
]
assert len(source.body) == 2
scope = dict(random=random, STAGES=stages)
exec(compile(source, "fixture generator", "exec"), scope)


def digest(value):
    data = json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    return hashlib.sha256(data.encode()).hexdigest()


# Integer bit j represents one complete assignment. The received constraints
# remove impossible assignments. A reveal also removes assignments, without
# adding or editing notes or running the trial's inference engine.
class Space:
    def __init__(self, crews):
        self.crews = crews
        worlds = ["".join(x) for x in itertools.product(crews, repeat=3)]
        self.all = (1 << len(worlds)) - 1
        self.unique = sum(1 << j for j, w in enumerate(worlds) if len(set(w)) == 3)
        self.masks = [
            {c: sum(1 << j for j, w in enumerate(worlds) if w[i] == c) for c in crews}
            for i in range(3)
        ]

    def restrict(self, claims):
        bits = self.all
        for i, allowed in claims:
            bits &= sum(self.masks[i][c] for c in set(allowed))
        return bits

    def performers(self, bits):
        return "".join(c for c, mask in self.masks[0].items() if bits & mask)

    def receipt(self, bits, stage):
        return {
            c: self.performers(bits & mask)
            for c, mask in self.masks[stage].items()
            if bits & mask
        }

    def decide(self, bits):
        check, approval = self.receipt(bits, 1), self.receipt(bits, 2)
        return (
            max(map(len, check.values())) < max(map(len, approval.values())),
            check,
            approval,
        )


space = Space(abc)
stats, extra, receipts, sectors = Counter(), Counter(), Counter(), Counter()
inputs = []
for row, real in scope["generate"](500, 2000):
    x = row["input"]
    inputs.append(digest(x))
    notes = [
        (stages.index(n["stage"]), n["allowed"])
        for n in x["notes"]
        if (n["kind"], n["event"]) == ("record", x["event"])
    ]
    unrestricted = space.restrict(notes)
    forced = unrestricted & space.unique
    permitted = forced if x["separate"] else unrestricted
    d, f, p = map(space.performers, (unrestricted, forced, permitted))
    if permitted:
        assert permitted & space.restrict(enumerate(real))
    stats["n"] += 1
    stats["direct_crew"] += len(d) == 1
    stats["resolved"] += len(p) == 1
    stats["open"] += len(p) > 1
    stats["conflict"] += len(p) == 0
    stats["forced_unsupported"] += len(f) == 1 and f != p
    # Narrowing three options to two still leaves an open verdict.
    stats["gained"] += len(d) > 1 and len(p) == 1
    extra["narrower_still_open"] += len(d) > len(p) > 1
    stats["wrong_crew"] += len(p) == 1 and p != real[0]
    if len(d) > 1 and len(p) == 1:
        assert len(p) == 1 and len(d) > 1 and x["separate"]
        extra["gains_without_did" if len(d) == 3 else "gains_with_partial_did"] += 1
        sectors[row["group"]] += 1
    if len(f) == 1 and f != p:
        assert len(p) > 1 and not x["separate"]
        extra["unsupported_wrong" if f != real[0] else "unsupported_lucky"] += 1
    if not f and p:
        extra["false_conflict"] += 1
        extra["false_conflict_hides_proven_crew"] += len(p) == 1
    if len(p) > 1:
        use_check, check, approval = space.decide(permitted)
        base = len(approval[real[2]]) == 1
        picked = len(check[real[1]]) == 1 if use_check else base
        receipts.update(
            dict(
                eligible=1,
                check_chosen=use_check,
                approval=base,
                chosen=picked,
                gain=picked and not base,
                loss=base and not picked,
            )
        )
        if use_check:
            extra["strict_check_still_open"] += not picked
            extra["strict_check_also_approval"] += base
        if not use_check and not base and len(check[real[1]]) == 1:
            assert max(map(len, check.values())) == max(map(len, approval.values()))
            extra["missed_opportunities_against_check"] += 1

# Complete domain audit. Any number of valid records at one stage reduces to
# one subset. Empty stage sets force conflict and cannot enter the receipt test.
subsets = ["".join(t) for size in (1, 2, 3) for t in itertools.combinations(abc, size)]
exhaustive = Counter()
for allowed in itertools.product(subsets, repeat=3):
    for constraint in [space.all, space.unique]:
        exhaustive["patterns"] += 1
        bits = space.restrict(enumerate(allowed)) & constraint
        if len(space.performers(bits)) <= 1:
            continue
        exhaustive["open_patterns"] += 1
        use_check, check, approval = space.decide(bits)
        if use_check:
            exhaustive["strict_check_patterns"] += 1
            assert all(len(v) == 1 for v in check.values())
            exhaustive["loss_patterns"] += int(any(len(v) > 1 for v in check.values()))

# Generalization stress, including the fourth crew D. Real event C performed,
# B checked, A approved. Minimax chooses check but approval is decisive here.
four = Space("ABCD")
bits = four.restrict(enumerate(("ABC", "AB", "AD"))) & four.unique
pick, check, approval = four.decide(bits)
assert pick and bits & four.restrict(enumerate("CBA"))
assert check["B"] == "AC" and approval["A"] == "C"
# A wrong unique checker record can produce a confident false assignment even
# with three crews and true separation. Actual ABC, reported checker A.
assert space.performers(space.restrict([(1, "A"), (2, "C")]) & space.unique) == "B"

report = json.loads((root / "trial/test.json").read_text())
assert digest(inputs) == report["input_digest"]
assert all(report["summary"][k] == n for k, n in stats.items())
assert all(report["groups"][k]["gained"] == n for k, n in sectors.items())
assert receipts == report["nextfact"]
assert extra["unsupported_wrong"] == report["latent"]["forced_wrong_actor"]
print(
    json.dumps(
        dict(
            input_digest=digest(inputs),
            counts=stats,
            gains=sectors,
            detail=extra,
            receipts=receipts,
            exhaustive=exhaustive,
            fourth_crew=dict(check=check, approval=approval),
        ),
        sort_keys=True,
        indent=2,
    )
)
