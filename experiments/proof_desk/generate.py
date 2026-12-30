"""Fresh fictional owner worlds. Never imports the matcher or its predictions."""
from __future__ import annotations

from random import Random

GROUPS = (
    "clean", "thin_pair", "common_layout", "copied_error", "rewritten_copy",
    "two_wrong", "two_with_copies", "minority_errors", "split", "absent",
    "three_wrong", "scope", "copied_truth", "partial_disclosure",
)
PER_GROUP = 64


def edits(rng):
    row = [0] * 12
    for i in rng.sample(range(12), rng.randint(3, 6)):
        row[i] = rng.randint(1, 24)
    return row


def copy_cells(rng, template, rewrite=False):
    cells = list(template)
    if rewrite:
        # Re-typeset with only a single carried edit, sometimes none.
        cells = edits(rng)
        if rng.randrange(2):
            i = rng.choice([i for i, x in enumerate(template) if x])
            cells[i] = template[i]
    else:
        for i in rng.sample(range(12), rng.randint(0, 4)):
            cells[i] = rng.choice([None, 0, rng.randint(1, 24)])
    return cells


def build(rng, family):
    people = ["p" + str(i) for i in rng.sample(range(1, 900000), rng.randint(3, 5))]
    owner, rival, other = people[:3]
    present = family != "absent"
    visible = people if present else people[1:]
    t, neighbour = ["t" + str(i) for i in rng.sample(range(1, 500000), 2)]
    profiles = [{"id": p, "qualified": True} for p in visible]
    # A group sets the stress condition. No case is redrawn because of its answer.
    good = bad = 0
    if family in ("clean", "common_layout", "scope"):
        good = rng.randint(3, 6)
    elif family == "thin_pair":
        good = 2
    elif family in ("copied_error", "rewritten_copy"):
        bad = 1
    elif family in ("two_wrong", "two_with_copies", "partial_disclosure"):
        bad = 2
    elif family == "minority_errors":
        good, bad = rng.randint(3, 6), rng.randint(1, 2)
    elif family == "split":
        good, bad = rng.randint(1, 2), 2
    elif family == "absent":
        bad = rng.randint(1, 2)
    elif family == "three_wrong":
        bad, good = 3, rng.randint(0, 2)
    elif family == "copied_truth":
        good = rng.randint(1, 3)
    else:
        raise ValueError("unknown challenge")
    docs, claims, context, latent = [], [], {}, {}
    ids = iter("s" + str(i) for i in rng.sample(range(1, 900000), 80))

    def add(profile, cells, publisher, parents=(), subject=t, kind=None,
            start="2026-07-01", end=None):
        sid = next(ids)
        docs.append({"id": sid, "parents": list(parents)})
        context[sid] = cells
        latent[sid] = publisher
        claims.append({"source": sid, "subject": subject, "profile": profile,
                       "kind": kind or rng.choice(["card", "return"]), "start": start, "end": end})
        return sid

    layout = rng.sample(range(12), 2)
    defaults = [rng.randint(1, 24), rng.randint(1, 24)]
    for publisher in range(good + bad):
        accurate = publisher < good
        answer = owner if accurate else rival
        if family in ("minority_errors", "split") and not accurate and rng.randrange(3) == 0:
            answer = other
        raw = edits(rng)
        if family == "common_layout":
            for pos, value in zip(layout, defaults):
                raw[pos] = value
        source = add(answer, raw, publisher)
        if family in ("copied_error", "rewritten_copy", "two_with_copies", "absent",
                      "partial_disclosure", "copied_truth"):
            mirrors = rng.randint(2, 5)
            for index in range(mirrors):
                disclosed = family == "partial_disclosure" and index % 2 == 0
                cells = copy_cells(rng, raw, family == "rewritten_copy")
                add(answer, cells, publisher, [source] if disclosed else [])
    if family == "scope":
        action = rng.randrange(3)
        if action == 0:
            add(owner, edits(rng), 100, subject=neighbour)
        elif action == 1:
            add(owner, edits(rng), 100, kind="deny")
        else:
            add(rival, edits(rng), 100, start=None)
    # Weak context, expired conflicts and mentions in different positions.
    for i in range(rng.randint(1, 3)):
        add(rng.choice(visible), edits(rng), 200+i, kind="mention")
    if rng.randrange(2):
        add(rival, edits(rng), 300, end="2026-11-01")
    for collection in (profiles, docs, claims):
        rng.shuffle(collection)
    case = {"target": t, "profiles": profiles, "as_of": "2026-12-28",
            "sources": docs, "claims": claims}
    return ({"case": case, "context": context},
            {"owner": owner if present else None, "family": family, "actual_publisher": latent,
             "correct_publishers": good, "wrong_publishers": bad})


def create(seed):
    rng = Random(seed)
    agenda = list(GROUPS) * PER_GROUP
    rng.shuffle(agenda)
    ids = rng.sample(range(1000, 90000000), len(agenda))
    cases, truth = {}, {}
    for i, group in zip(ids, agenda):
        key = "c" + str(i)
        cases[key], truth[key] = build(rng, group)
    return cases, truth
