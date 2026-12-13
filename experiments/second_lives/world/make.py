"""Generate fictional truth and observations. This module never invokes the reader."""

from pathlib import Path
import random, json, hashlib, gzip, itertools, collections, sys

settings = json.loads(Path("world/settings.json").read_text())
sectors = list(settings)
names1 = "Copper Maple Stone Lake River Meadow Marsh Field Coast Bell Cedar Ash Salt Oak Alder Willow Mint Crown Rose Lime".split()
names2 = "Turn Reach Vale Bridge Hill Place Shore Ferry Acre Cross".split()
firms = {
    d: [n + " " + m + " " + s for n, m in itertools.product(names1, names2)]
    for d, s in zip(sectors, ["Freight", "Works", "Productions", "Digital", "Press"])
}


def jobset(d, k, rng):
    # One pair of roles at the same employer, then three different roles with at least one external move.
    seq = [d] * 5
    if rng.random() < 0.4:
        prev = rng.choice([x for x in sectors if x != d])
        if k >= 2:
            seq[:2] = [prev] * 2
        else:
            seq[3:] = [prev] * 2
    return seq


def career(i, d, j):
    rng = random.Random(8127013 + i)
    who = "W%04d" % i
    operator = "A%04d" % i
    k = rng.randrange(5)
    letter = jobset(d, k, rng)
    start = rng.randrange(2004, 2016)
    employers = {b: rng.sample(firms[b], 4) for b in sorted(set(letter))}
    truth = "delivery" if j < 300 else "pilot" if j < 450 else "support"
    jobs = []
    for a, b in enumerate(letter):
        y = start + a * 2
        src = settings[b]
        org = employers[b][[0, 0, 1, 2, 2][a]]
        site = rng.choice(src["sites"])
        task, verb, pilot, deploy, metric = rng.choice(src["tasks"])
        r = truth if a == k else rng.choice(["pilot", "delivery", "support"])
        action = {
            "pilot": "ran " + pilot,
            "delivery": verb,
            "support": "prepared the schedule for " + deploy,
        }[r]
        improved = rng.choice([True, False]) if a != k else j % 2 == 0
        # Years describe full fictional assignments. The event occurs within that assignment.
        jobs.append(
            dict(
                id=f"J{y}-{i:04d}-{a+1}",
                setting=b,
                year=y + 1,
                employer=org,
                role=src["jobs"][a],
                start=y,
                end=y + 1,
                site=site,
                scope=rng.randint(20, 65) if a == k else rng.randint(1, 19),
                change=task,
                did=action,
                mode=r,
                verb=verb,
                pilot=pilot,
                delivery=deploy,
                metric=metric,
                improved=improved,
                performer=who if r == "delivery" else operator,
            )
        )
    return dict(worker=who, history=jobs, target=k)


def build():
    for f, d in enumerate(sectors):
        distribution = list(range(600))
        random.Random(49062 + f).shuffle(distribution)
        pos_no = neg_no = 0
        for n, j in enumerate(distribution):
            i = f * 600 + n + 1
            v = career(i, d, j)
            t = v["history"][v["target"]]
            pos = t["mode"] == "delivery"
            # Independently permuted within the target cases by setting.
            if pos:
                backup = pos_no % 4 == 0
                excluded = False
                pos_no += 1
            else:
                backup = False
                excluded = neg_no % 2 == 0
                neg_no += 1
            yield v, backup, excluded


def save(path, rows):
    with Path(path).open("wb") as out:
        with gzip.GzipFile(
            mode="wb", fileobj=out, filename="", mtime=0, compresslevel=4
        ) as z:
            for obj in rows:
                z.write(
                    (
                        json.dumps(obj, separators=(",", ":"), ensure_ascii=False)
                        + "\n"
                    ).encode()
                )


def truthrun():
    data = [v for v, b, x in build()]
    save("world/truth.jsonl.gz", data)
    print(
        "careers",
        len(data),
        "jobs",
        sum(len(t["history"]) for t in data),
        "targets",
        collections.Counter(t["history"][t["target"]]["mode"] for t in data),
    )
    print(
        "cross-domain",
        sum(len({j["setting"] for j in t["history"]}) > 1 for t in data),
        "declines",
        sum(not j["improved"] for t in data for j in t["history"]),
    )


if __name__ == "__main__" and sys.argv[-1] == "truth":
    truthrun()


def documents(v, backup, excluded):
    who = v["worker"]
    idx = v["target"]
    t = v["history"][idx]
    alt = "A" + who[1:]
    issuer = t["employer"]
    year = t["year"]
    event = t["id"]
    ticket = "T" + str(int(who[1:]) % 17 + 1)
    action = t["verb"]
    ran = t["mode"] == "delivery"
    counterpart = "X" + who[1:]
    other = alt if ran else who
    phase = "delivery"
    details = dict(
        worker=who,
        event=event,
        task=action,
        issuer=issuer,
        year=year,
        site=t["site"],
        field=t["setting"],
    )

    def note(
        code,
        kind,
        actor="",
        ev=event,
        step=phase,
        ref=ticket,
        org=issuer,
        act=action,
        txt="",
        dated=None,
    ):
        return dict(
            root=code,
            issuer=org,
            ref=ref,
            kind=kind,
            event=ev,
            action=act,
            person=actor,
            phase=step,
            decoration=txt,
            dated=dated,
        )

    def receipt(code, actor, kind="performed", ev=event, stamp=None):
        return note(
            code,
            kind,
            actor,
            ev,
            txt=(
                f"{actor} {action}."
                if kind == "performed"
                else f'The record explicitly excludes {actor} from {t["delivery"]}.'
            ),
            dated=stamp,
        )

    brief = note(
        "B1", "summary", who, txt=f'{who} worked on the change at {t["site"]}.'
    )
    member = note(
        "B2", "member", who, txt=f"{issuer} listed {who} on the project team in {year}."
    )
    eligible = note(
        "B3",
        "context",
        who,
        step="pilot",
        txt=f'{issuer} scheduled {t["pilot"]} before {t["delivery"]}.',
    )

    def outcome(good):
        return note(
            "B4",
            "outcome",
            step="result",
            txt=t["metric"].capitalize() + (" fell." if good else " rose."),
        )

    primary = receipt(
        "B5",
        who if ran or excluded else alt,
        "denied" if excluded else "performed",
        stamp=year,
    )
    supporting = [receipt("B6", who, stamp=year)] if backup else []
    fake = receipt("B7", who, "denied" if ran else "performed", stamp=year)
    look = note("B8", "index", txt=f"{issuer} assigned ticket {ticket} to {event}.")
    foreign = note(
        "B9",
        "index",
        ev="Z" + who[1:],
        org="Outside Office",
        txt=f"Outside Office used {ticket} on another assignment.",
    )
    shadow = note(
        "B10",
        "index",
        ev=counterpart,
        txt=f"{issuer} also used {ticket} for {counterpart} in {year-1}.",
    )
    second = receipt(
        "B11", other, ev="", stamp=(year - 1 if (int(who[1:]) % 3) != 0 else None)
    )
    unlike = note(
        "B12",
        "performed",
        who,
        ev="",
        org="Outside Office",
        txt=f"Outside Office recorded {who} on its own {ticket}.",
    )

    def copy(f):
        return dict(f, decoration="Reprint · " + f["decoration"])

    common = [brief, member, eligible, outcome(t["improved"])]
    proof = [primary, copy(primary)] + supporting
    thin = dict(brief, decoration=f'{who} · {t["role"]}.')
    praise = dict(
        brief,
        decoration=f'{who} led the entire transformation at {t["site"]} from idea to rollout.',
    )
    polished = {"support": praise, "delivery": thin, "pilot": brief}[t["mode"]]
    header = [polished] + common[1:]
    part = dict(primary, event="")
    nonlocal_links = [look, foreign, unlike, part, copy(part)] + supporting
    leaked = [*nonlocal_links, second]
    staged = note("B5", "performed", who, step="pilot", txt=f'{who} ran {t["pilot"]}.')
    if not ran and t["mode"] == "support":
        staged = note(
            "B5", "performed", alt, step="pilot", txt=f'{alt} ran {t["pilot"]}.'
        )
    packets = {
        "file": common + proof,
        "cut": common + supporting,
        "gloss": header + proof,
        "thin": [thin] + common[1:],
        "parts": common + nonlocal_links,
        "clash": common + leaked + [shadow],
        "hole": common + leaked,
        "false": common + proof + [fake],
        "copies": common + proof + [fake] + [copy(fake) for k in range(6)],
        "alone": common + [fake],
        "outcome": common[:3] + [outcome(not t["improved"])] + proof,
        "layout": [
            dict(f, decoration="Award-winning project · " + f["decoration"])
            for f in reversed(common + proof)
        ],
        "phase": common + [staged] + supporting,
    }
    for kind, rows in packets.items():
        yield {"claim": details, "condition": kind, "records": rows}


def observations():
    for v, backup, excluded in build():
        yield from documents(v, backup, excluded)


if __name__ == "__main__" and sys.argv[-1] == "observe":
    save("world/packets.jsonl.gz", observations())
    print("packets written")
