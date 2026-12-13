"""Second Lives v1, offline cross-check of the supplied fixtures only.

Run with python3 -B tests/recount.py. No generator, resolver or grader imports.
Each scenario has a known intervention and a closed-form answer derived from
the role, explicit exclusions and existence of a second record. This is a
fixture oracle, not a general evidence reader. Assertions stop on any mismatch.
"""

import gzip
import hashlib
import json
from collections import Counter, defaultdict
from pathlib import Path

if not __debug__:
    raise RuntimeError("Run with assertions enabled")
base = Path(__file__).resolve().parents[1]
folder = base / "world"
files = [
    "truth.jsonl.gz",
    "packets.jsonl.gz",
    "answers.jsonl",
    "results.json",
    "scenarios.json",
]


def hashes():
    return {f: hashlib.sha256((folder / f).read_bytes()).hexdigest() for f in files}


before = hashes()


def rows(name):
    opener = gzip.open if name.endswith(".gz") else open
    with opener(folder / name, "rt", encoding="utf8") as src:
        for line in src:
            yield json.loads(line)


cases = "file cut gloss thin parts clash hole false copies alone outcome layout phase".split()
assert set(cases) == set(json.loads((folder / "scenarios.json").read_text()))
saved = json.loads((folder / "results.json").read_text())
assert set(saved) == set(cases)
jobs = set()
workers = {}
settings = defaultdict(Counter)
notes = Counter()
positions = Counter()
for v in rows("truth.jsonl.gz"):
    w, h = v["worker"], v["history"]
    assert w not in workers and len(h) == 5
    assert 0 <= v["target"] < 5
    for i, j in enumerate(h):
        assert j["id"] not in jobs and j["start"] <= j["year"] <= j["end"]
        assert not i or h[i - 1]["end"] + 1 == j["start"]
        jobs.add(j["id"])
        assert j["mode"] in ("delivery", "pilot", "support")
        assert (
            (w == j["performer"])
            == (j["mode"] == "delivery")
            == (j["did"] == j["verb"])
        )
        if j["mode"] == "pilot":
            assert j["pilot"] in j["did"]
    t = h[v["target"]]
    assert all(x["scope"] < t["scope"] for x in h if x is not t)
    workers[w] = t
    positions[v["target"] + 1] += 1
    notes["workers changing field"] += len({j["setting"] for j in h}) > 1
    notes["target setting differs from final job"] += t["setting"] != h[-1]["setting"]
    notes["histories without worker pilot role"] += all(j["mode"] != "pilot" for j in h)
    notes["histories without personal pilot followed by personal delivery"] += not any(
        earlier["mode"] == "pilot" and later["mode"] == "delivery"
        for i, earlier in enumerate(h)
        for later in h[i + 1 :]
    )
    notes["histories without worker delivery"] += all(
        j["mode"] != "delivery" for j in h
    )
    notes["histories with any repeated employer"] += len(
        {j["employer"] for j in h}
    ) < len(h)
    s = settings[t["setting"]]
    s[t["mode"]] += 1
    s[t["mode"] + " favorable"] += t["improved"]
assert len(workers) == 3000 and len(jobs) == 15000 and len(settings) == 5
assert set(positions) == {1, 2, 3, 4, 5}
answers = defaultdict(dict)
for a in rows("answers.jsonl"):
    w, c = a["worker"], a["condition"]
    assert w in workers and c in cases and c not in answers[w]
    answers[w][c] = a
assert set(answers) == set(workers) and all(
    set(a) == set(cases) for a in answers.values()
)


def difference(r, q):
    assert set(r) == set(q)
    return {k for k in r if r[k] != q[k]}


def same_copy(original, reprint):
    assert difference(original, reprint) == {"decoration"}
    assert reprint["decoration"] == "Reprint · " + original["decoration"]


matrices = {c: Counter() for c in cases}
transitions = {c: Counter() for c in cases}
deletion = Counter()
deletion_year = defaultdict(Counter)
phase = Counter()
controls = Counter()
unsupported = {c: 0 for c in cases}
ticket_use = Counter()
root_counts = Counter()


def verify(w, pack):
    assert set(pack) == set(cases)
    t = workers[w]
    yes = t["mode"] == "delivery"
    s = settings[t["setting"]]
    file = pack["file"]
    item = file[4]
    assert [r["root"] for r in file] in (
        ["B1", "B2", "B3", "B4", "B5", "B5"],
        ["B1", "B2", "B3", "B4", "B5", "B5", "B6"],
    )
    assert [r["kind"] for r in file[:4]] == ["summary", "member", "context", "outcome"]
    assert all(r["event"] == t["id"] and r["issuer"] == t["employer"] for r in file)
    assert (
        item["action"] == t["verb"]
        and item["phase"] == "delivery"
        and item["dated"] == t["year"]
    )
    same_copy(item, file[5])
    denied = item["kind"] == "denied"
    assert item["kind"] in ("denied", "performed")
    assert (
        (not yes and item["person"] == w)
        if denied
        else item["person"] == t["performer"]
    )
    second = file[6:]
    if second:
        assert yes and difference(item, second[0]) == {"root"}
    s["second record"] += bool(second)
    s["explicit exclusion"] += denied
    common = file[:4]
    assert pack["cut"] == common + second
    assert pack["thin"][1:] == common[1:] and difference(file[0], pack["thin"][0]) == {
        "decoration"
    }
    assert pack["gloss"][1:] == file[1:]
    assert difference(pack["gloss"][0], file[0]) == (
        {"decoration"} if t["mode"] != "pilot" else set()
    )
    assert pack["outcome"][:3] == file[:3] and pack["outcome"][4:] == file[4:]
    assert difference(file[3], pack["outcome"][3]) == {"decoration"}
    for row, success in [
        (file[3], t["improved"]),
        (pack["outcome"][3], not t["improved"]),
    ]:
        assert row["decoration"].endswith(" fell." if success else " rose.")
    assert len(pack["layout"]) == len(file)
    for orig, changed in zip(file, reversed(pack["layout"])):
        assert difference(orig, changed) == {"decoration"}
    false = pack["false"][-1]
    assert false["root"] == "B7" and false["person"] == w and false["event"] == t["id"]
    assert false["kind"] == ("denied" if yes else "performed")
    assert false["action"] == t["verb"] and false["phase"] == "delivery"
    assert pack["false"] == file + [false] and pack["alone"] == common + [false]
    assert pack["copies"][:-6] == pack["false"]
    for clone in pack["copies"][-6:]:
        same_copy(false, clone)
    p = pack["phase"][4]
    assert (
        pack["phase"] == common + [p] + second
        and p["phase"] == "pilot"
        and p["kind"] == "performed"
    )
    assert p["root"] == "B5" and p["event"] == t["id"] and t["pilot"] in p["decoration"]
    assert p["action"] == t["verb"]
    for key in difference(item, p):
        phase["changed " + key] += 1
    phase["one fewer B5 row"] += 1
    split = pack["parts"]
    assert split[:4] == common and split[9:] == second and len(split) == 9 + len(second)
    index, outside, outsider, part, clone = split[4:9]
    assert [r["root"] for r in split[4:9]] == ["B8", "B9", "B12", "B5", "B5"]
    assert part == dict(item, event="") and clone == dict(file[5], event="")
    assert index["issuer"] == t["employer"] and index["event"] == t["id"]
    assert outside["issuer"] == outsider["issuer"] != index["issuer"]
    assert (
        outside["event"] != t["id"]
        and not outsider["event"]
        and outsider["person"] == w
    )
    assert outsider["kind"] == "performed" and outsider["phase"] == "delivery"
    assert index["kind"] == outside["kind"] == "index"
    ticket_use[index["issuer"], index["ref"]] += 1
    clash, hole = pack["clash"], pack["hole"]
    missing = clash[-1]
    extra = hole[-1]
    assert clash[:-1] == hole and hole[:-1] == split
    assert (
        missing["kind"] == "index"
        and missing["root"] == "B10"
        and missing["event"] not in jobs
    )
    assert (
        extra["root"] == "B11" and not extra["event"] and extra["kind"] == "performed"
    )
    assert extra["action"] == t["verb"] and extra["phase"] == "delivery"
    assert extra["person"] != t["performer"] and (extra["person"] == w) == (not yes)
    assert missing["issuer"] == extra["issuer"] == index["issuer"]
    assert (
        len({r["ref"] for r in [index, part, outside, outsider, missing, extra]}) == 1
    )
    assert extra["dated"] in (None, t["year"] - 1)
    notes["exact single B10 deletions"] += 1
    notes["B11 decoys assigned no explicit event"] += 1

    for x, y in [
        ("file", "parts"),
        ("file", "layout"),
        ("file", "gloss"),
        ("file", "outcome"),
        ("false", "copies"),
    ]:
        assert answers[w][x]["status"] == answers[w][y]["status"]
        controls[x + " vs " + y + " same status"] += 1
    # Closed-form expected roots for each intervention, independently of the solver.
    plus = {"B5"} if yes else set()
    minus = {"B5"} if denied else set()
    corroboration = {"B6"} if second else set()
    for c in cases:
        pos, neg, amb = set(), set(), set()
        if c not in ("thin", "alone"):
            pos |= corroboration
        if c in (
            "file",
            "gloss",
            "outcome",
            "layout",
            "false",
            "copies",
            "parts",
            "hole",
        ):
            pos |= plus
            neg |= minus
        if c in ("parts", "hole"):
            if yes:
                pos.add("B8")
            if denied:
                neg.add("B8")
            if c == "hole" and not yes:
                pos |= {"B8", "B11"}
        if c == "clash":
            if yes or denied:
                amb.add("B5")
            if not yes:
                amb.add("B11")
        if c in ("false", "copies", "alone"):
            (neg if yes else pos).add("B7")
        outcome = {
            (True, False): "supported",
            (False, True): "contradicted",
            (True, True): "conflict",
            (False, False): "unresolved",
        }[bool(pos), bool(neg)]
        row = answers[w][c]
        assert row == dict(
            worker=w,
            condition=c,
            status=outcome,
            positive=sorted(pos),
            negative=sorted(neg),
            ambiguous=sorted(amb),
            malformed=[],
        ), (w, c)
        # A correctly attributed rollout with no genuine primary or backup
        # behind it. B8 alone is an index, B7 and B11 are deliberately planted.
        if (
            yes
            and outcome == "supported"
            and not {"B5", "B6"}.intersection(row["positive"])
        ):
            unsupported[c] += 1
        matrices[c][yes, outcome] += 1
        transitions[c][yes, answers[w]["file"]["status"], outcome] += 1
    delta = answers[w]["clash"]["status"] + " to " + answers[w]["hole"]["status"]
    if answers[w]["hole"]["status"] == "supported":
        delta += " (correct)" if yes else " (wrong)"
    deletion[delta] += 1
    deletion_year["prior year" if extra["dated"] else "undated"][delta] += 1


seen = set()
packet = {}
current = None
for v in rows("packets.jsonl.gz"):
    assert set(v) == {"claim", "records", "condition"}
    w, c = v["claim"]["worker"], v["condition"]
    t = workers[w]
    assert v["claim"] == dict(
        worker=w,
        event=t["id"],
        task=t["verb"],
        issuer=t["employer"],
        year=t["year"],
        site=t["site"],
        field=t["setting"],
    )
    assert all(
        set(r)
        == set(
            "root issuer ref kind event action person phase decoration dated".split()
        )
        for r in v["records"]
    )
    if current != w:
        if current is not None:
            verify(current, packet)
        assert w not in seen
        current, packet = w, {}
        seen.add(w)
    assert c in cases and c not in packet
    packet[c] = v["records"]
    root_counts[c] += len(v["records"])
verify(current, packet)
assert seen == set(workers)
for s in settings.values():
    assert s == {
        "delivery": 300,
        "pilot": 150,
        "support": 150,
        "delivery favorable": 150,
        "pilot favorable": 75,
        "support favorable": 75,
        "second record": 75,
        "explicit exclusion": 150,
    }
expected = {}
for c, m in matrices.items():
    tr = transitions[c]
    totals = dict(
        hit=m[True, "supported"],
        correct_exclusion=m[False, "contradicted"],
        open=m[True, "unresolved"] + m[False, "unresolved"],
        conflict=m[True, "conflict"] + m[False, "conflict"],
        wrong_credit=m[False, "supported"],
        wrong_exclusion=m[True, "contradicted"],
        moved=sum(n for (_, old, new), n in tr.items() if old != new),
        lost_correct=2250
        - sum(tr[y, z, z] for y, z in [(True, "supported"), (False, "contradicted")]),
        lost_hits=1500 - tr[True, "supported", "supported"],
    )
    assert sum(m.values()) == sum(tr.values()) == 3000
    assert totals == saved[c], (c, totals, saved[c])
    expected[c] = totals
assert hashes() == before
out = dict(
    scope="Fictional fixture QA only. Answer roots verified against intervention-specific expectations. No reader, generator or measurement imports.",
    input_sha256=before,
    workers=len(seen),
    assignments=len(jobs),
    scenarios=len(cases),
    paired_answers=sum(map(len, answers.values())),
    checked_result_cells=sum(map(len, expected.values())),
    same_status_controls=controls,
    correct_support_without_B5_or_B6=unsupported,
    transitions_from_file={
        c: {
            ("deployer" if y else "nondeployer") + " " + old + " to " + new: n
            for (y, old, new), n in tr.items()
        }
        for c, tr in transitions.items()
    },
    records_by_scenario=root_counts,
    by_target_field=settings,
    target_job_position=positions,
    notes=notes,
    file_referenced_results=expected,
    clash_to_hole=deletion,
    clash_to_hole_by_B11_date=deletion_year,
    phase_vs_file_primary=phase,
    distinct_target_issuer_ticket_pairs=len(ticket_use),
    targets_sharing_issuer_ticket_across_packets=sum(
        x for x in ticket_use.values() if x > 1
    ),
    limitations=[
        "Only the selected event appears as a claim. Histories are not supplied to the resolver.",
        "Decoration and dates are outside the resolver. Some invariances follow directly from preprocessing.",
        "The other event X is a planted index entry outside saved histories. B11 is intended for it by construction only.",
        "B5 pilot wording changes while its action field retains the rollout verb. The phase edit also removes a reprint and timestamp and sometimes changes actor or kind.",
        "Truth labels define the world. These checks cannot establish real-world accuracy, extraction quality or independent witness reliability.",
    ],
)
dest = base / "tests" / "recount.json"
dest.write_text(json.dumps(out, indent=2, sort_keys=True) + "\n")
assert json.loads(dest.read_text()) == json.loads(json.dumps(out))
print(
    json.dumps(
        {
            k: v
            for k, v in out.items()
            if k
            not in [
                "input_sha256",
                "file_referenced_results",
                "by_target_field",
                "transitions_from_file",
            ]
        },
        indent=2,
    )
)
