"""Generate visible evidence separately from four successive jobs and latent assignments."""

import random, json, hashlib
from pathlib import Path
from switchyard import STAGES

areas = {
    "freight": [
        "rebook a carrier",
        "open a return route",
        "redirect a shipment",
        "transfer a warehouse",
    ],
    "events": [
        "book a venue",
        "install an exhibit",
        "run an on-site demo",
        "move the exhibit",
    ],
    "delivery": [
        "publish a release plan",
        "open a handoff queue",
        "reconcile a site change",
        "cut over the service",
    ],
    "process": [
        "compare two print runs",
        "change paper feed",
        "verify production yield",
        "revise a print process",
    ],
    "imaging": [
        "calibrate a lens",
        "capture a mural",
        "archive a frame set",
        "verify digitized art",
    ],
}


def generate(begin, end):
    for i in range(begin, end):
        r = random.Random(81021 + i)
        area = list(areas)[i % len(areas)]
        first = r.sample("ABC", 3)
        last = first
        for j, task in enumerate(areas[area]):
            event = "W%04d-%d" % (i, j + 1)
            separate = bool(r.randrange(2))
            team = r.sample("ABC", 3) if separate else r.choices("ABC", k=3)
            notes = []

            def add(stage, allowed, source, kind="record", code=event):
                notes.append(
                    dict(
                        event=code,
                        stage=stage,
                        allowed="".join(sorted(set(allowed))),
                        kind=kind,
                        origin=source,
                    )
                )

            for k, s in enumerate(STAGES):
                mode = r.randrange(6)
                if mode in [0, 1]:
                    continue
                if mode in [2, 3]:
                    add(s, [team[k], r.choice("ABC".replace(team[k], ""))], s + " log")
                if mode == 4:
                    add(s, team[k], s + " receipt")
                if mode == 5:
                    for a in "ABC".replace(team[k], ""):
                        add(s, team[k] + a, s + " pair " + a)
            add("did", last[0], "roster", "plan")
            add("did", team[2], "announcement", "publicity")
            add("did", last[0], "older dispatch", "record", "W%04d-%d" % (i, j))
            if r.random() < 0.12:
                s = r.choice(STAGES)
                add(s, "A", "signed left")
                add(s, "C", "signed right")
            if r.randrange(2):
                notes.append(dict(r.choice(notes)))
            r.shuffle(notes)
            yield dict(
                id=event,
                group=area,
                input=dict(event=event, work=task, separate=separate, notes=notes),
            ), "".join(team)
            last = team


def gold(o):
    # Independent two-slot matching condition after fixing each possible performer.
    def permitted(stage):
        return {
            c
            for c in "ABC"
            if all(
                c in n["allowed"]
                for n in o["notes"]
                if n["stage"] == stage
                and n["event"] == o["event"]
                and n["kind"] == "record"
            )
        }

    can = []
    for a in sorted(permitted("did")):
        b = permitted("checked")
        c = permitted("approved")
        if o["separate"]:
            b.discard(a)
            c.discard(a)
        if b and c and (not o["separate"] or len(b | c) >= 2):
            can.append(a)
    return "conflict" if not can else can[0] if len(can) == 1 else "open"


def sha(obj):
    return hashlib.sha256(
        json.dumps(
            obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False
        ).encode()
    ).hexdigest()
