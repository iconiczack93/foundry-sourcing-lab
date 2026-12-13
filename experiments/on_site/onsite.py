"""On Site. A reproducible decision after a reader tags a piece of prose."""

import re

CREWS = {"Alder", "Beacon", "Copper"}


def decide(x, mode="guarded"):
    assert mode in ("direct", "guarded", "shortcut")
    direct, options, denied, duty, barred, names = (
        set(x[k]) for k in ("direct", "options", "denied", "duty", "barred", "names")
    )
    assert direct | options | denied | duty | barred <= names <= CREWS
    assert barred <= duty
    if x["conflict"] or direct & denied:
        return "conflict"
    if not x["done"] or x["joint"]:
        return "open"
    if len(direct) > 1:
        return "open"
    if direct:
        return next(iter(direct))
    if mode == "direct":
        return "open"
    if mode == "guarded" and not x["closed"]:
        return "open"
    possible = (
        (options if x["closed"] else names)
        - denied
        - (duty if mode == "shortcut" else barred)
    )
    if not possible:
        return "conflict"
    return next(iter(possible)) if len(possible) == 1 else "open"


def row(note, tags):
    names = sorted(set(re.findall(r"\b(?:Alder|Beacon|Copper)\b", note)))

    def decode(s):
        return [dict(A="Alder", B="Beacon", C="Copper")[z] for z in s]

    status, direct, options, denied, duty, barred, reason = tags
    assert status in ("done", "unknown", "conflict", "joint")
    return dict(
        done=status in ("done", "joint"),
        conflict=status == "conflict",
        joint=status == "joint",
        direct=decode(direct),
        closed=bool(options),
        options=decode(options),
        denied=decode(denied),
        duty=decode(duty),
        barred=decode(barred),
        names=names,
        reason=reason,
    )


def score(cases, annotations):
    assert {c["id"] for c in cases} == set(annotations) and len(cases) == len(
        annotations
    )
    out = {}
    for c in cases:
        note = c["input"]["note"]
        i = c["id"]
        tags = annotations[i]
        x = row(note, tags)
        answers = {m: decide(x, m) for m in ("direct", "guarded", "shortcut")}
        for control in (
            row("\n".join(note.split()), tags),
            dict(x, issuer="Outside desk"),
            dict(x, names=x["names"][::-1]),
        ):
            assert {m: decide(control, m) for m in answers} == answers
        out[i] = dict(**answers, **x)
    return out
