"""Reproducible fixture comparison and controls. No network or personal data."""

import json, sys, hashlib
from pathlib import Path
from collections import Counter
from foundry import generate, gold, sha
from switchyard import solve, ask, feasible, METHODS, STAGES


def counts(rows):
    bad = lambda y: y["linked"] in ("A", "B", "C") and y["linked"] != y["truth"]
    return dict(
        n=len(rows),
        **{m: sum(x[m] == x["truth"] for x in rows) for m in METHODS},
        resolved=sum(x["truth"] in ("A", "B", "C") for x in rows),
        open=sum(x["truth"] == "open" for x in rows),
        conflict=sum(x["truth"] == "conflict" for x in rows),
        wrong_crew=sum(bad(x) for x in rows),
        direct_crew=sum(
            x["direct"] == x["truth"] and x["truth"] in ("A", "B", "C") for x in rows
        ),
        forced_unsupported=sum(
            x["always"] in ("A", "B", "C") and x["always"] != x["truth"] for x in rows
        ),
        lost=sum(x["direct"] == x["truth"] != x["linked"] for x in rows),
        gained=sum(x["linked"] == x["truth"] != x["direct"] for x in rows),
        control_changes=sum(x["change"] for x in rows)
    )


def judge(o):
    ans = {m: solve(o, m) for m in METHODS}
    a = ans["linked"]
    shifted = dict(o, work="Prestigious global team | " + o["work"].upper())
    changed = [
        dict(o, notes=list(reversed(o["notes"]))),
        shifted,
        dict(o, notes=o["notes"] + o["notes"][:1]),
        dict(
            o,
            notes=o["notes"]
            + [
                dict(
                    event=o["event"] + "-other",
                    stage="did",
                    allowed="B",
                    origin="distractor",
                    kind="record",
                )
            ],
        ),
    ]
    return dict(**ans, change=sum(solve(x) != a for x in changed))


def run(part, root):
    if part == "test":
        assert (
            json.loads((root / "practice.json").read_text())["decision"]
            == "keep for next test"
        )
    start, end = (0, 500) if part == "practice" else (500, 2000)
    rows = []
    nextfact = Counter()
    pool = []
    prints = []
    worlds = Counter()
    for rec, team in generate(start, end):
        o = rec["input"]
        y = judge(o)
        ref = gold(o)
        rows.append(
            dict(
                id=rec["id"], group=rec["group"], separate=o["separate"], truth=ref, **y
            )
        )
        prints.append(sha(o))
        if len(pool) < 60:
            pool.append(rec)
        if y["linked"] in ("A", "B", "C"):
            worlds["wrong_actor"] += int(y["linked"] != team[0])
        if y["always"] in ("A", "B", "C"):
            worlds["forced_wrong_actor"] += int(y["always"] != team[0])
        if ref != "open":
            continue
        w = feasible(o)
        idx = ask(w)

        def reveal(k):
            n = dict(
                event=o["event"],
                stage=STAGES[k],
                allowed=team[k],
                kind="record",
                origin="later receipt",
            )
            result = solve(dict(o, notes=o["notes"] + [n]))
            assert result in (team[0], "open")
            return result == team[0]

        opt, base = reveal(idx), reveal(2)
        nextfact.update(
            dict(
                eligible=1,
                chosen=opt,
                approval=base,
                gain=opt and not base,
                loss=base and not opt,
                check_chosen=idx == 1,
            )
        )
    summary = counts(rows)
    groups = {
        a: counts([r for r in rows if r["group"] == a])
        for a in sorted(set(r["group"] for r in rows))
    }
    sep = {
        str(b): counts([r for r in rows if r["separate"] == b]) for b in (False, True)
    }
    passed = summary["linked"] > summary["direct"] and not any(
        summary[k] for k in ("lost", "wrong_crew", "control_changes")
    )
    data = dict(
        part=part,
        groups=groups,
        separation=sep,
        summary=summary,
        nextfact=dict(nextfact),
        latent=dict(worlds),
        decision="keep for next test" if passed else "do not advance",
        input_digest=sha(prints),
        rows_digest=sha(rows),
    )
    for name, obj in [
        (part, data),
        (part + "-rows", rows),
        (part + "-examples", pool),
        (part + "-hashes", prints),
    ]:
        with (root / (name + ".json")).open("x") as file:
            json.dump(obj, file, sort_keys=True, indent=2)
    print(summary, dict(nextfact), dict(worlds))


if __name__ == "__main__":
    assert sys.argv[1] in ("practice", "test")
    run(sys.argv[1], Path(sys.argv[2]))
