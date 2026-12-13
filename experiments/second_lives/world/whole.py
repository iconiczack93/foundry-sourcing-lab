"""Post-hoc sensitivity in the same fictional world. Access to the oracle stays in generate()."""

from pathlib import Path
from collections import Counter, defaultdict
import gzip, json, sys, hashlib

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from credit import Fact, resolve
from dataclasses import replace, asdict


def bucket(code, n):
    return int.from_bytes(hashlib.sha256(code.encode()).digest()[:8], "big") % n


def generate():
    with gzip.open("world/truth.jsonl.gz") as f:
        for line in f:
            o = json.loads(line)
            who = o["worker"]
            h = o["history"]
            index = []
            claims = []
            acts = []
            context = []
            for i, j in enumerate(h):
                ref = "T" + str(int(who[1:]) % 17 + 1)
                org = j["employer"]
                eid = j["id"]
                verb = j["verb"]
                yr = j["year"]
                index.append(Fact("I" + str(i), org, ref, "index", eid))
                stamp = yr if bucket("date/" + eid, 3) else None
                acts.append(
                    (
                        Fact(
                            "A" + str(i),
                            org,
                            ref,
                            "performed",
                            "",
                            verb,
                            j["performer"],
                            "delivery",
                        ),
                        stamp,
                    )
                )
                context.append(
                    Fact(
                        "C" + str(i),
                        org,
                        ref,
                        "summary",
                        eid,
                        verb,
                        who,
                        "context",
                        f"{j['start']}–{j['end']} · {j['role']}, {j['site']} · {j['change']}.",
                    )
                )
                claims.append(
                    dict(
                        event=eid,
                        org=org,
                        year=yr,
                        site=j["site"],
                        worker=who,
                        action=verb,
                        field=j["setting"],
                    )
                )
            for i, q in enumerate(claims):
                siblings = [
                    k
                    for k, item in enumerate(index)
                    if item.issuer == q["org"] and k != i
                ]
                assert len(siblings) <= 1
                sibling = siblings[0] if siblings else None
                thin = [z for k, z in enumerate(index) if k != sibling]
                reissued = [
                    replace(a, event=index[k].event) if a.issuer == q["org"] else a
                    for k, (a, yr) in enumerate(acts)
                ]
                plain = [a for a, yr in acts]
                valid = [
                    a
                    for a, yr in acts
                    if a.issuer != q["org"] or yr is None or yr == q["year"]
                ]
                dated = [a for a, yr in acts if a.issuer != q["org"] or yr == q["year"]]
                complete = context + index + plain
                broken = context + thin + plain
                repaired = context + thin + reissued
                available = bucket("issuer/" + who + "/" + q["org"], 2) == 0
                # Synthetic case edits acting on one field of one reissued event only.
                altered = {k: list(repaired) for k in ["actor", "phase"]}
                place = len(context) + len(thin) + i
                row = repaired[place]
                altered["actor"][place] = replace(
                    row, person="Other" if row.person == who else who
                )
                altered["phase"][place] = replace(row, phase="pilot")
                obs = {
                    "intact": complete,
                    "lost": broken,
                    "year": context + thin + valid,
                    "strict": context + thin + dated,
                    "partial": repaired if available else broken,
                    "reissue": repaired,
                    **altered,
                }
                truth = dict(
                    performed=h[i]["performer"] == who,
                    mode=h[i]["mode"],
                    sibling=sibling is not None,
                    same_task=(
                        sibling is not None and h[sibling]["verb"] == q["action"]
                    ),
                    actual_root="A" + str(i),
                    receipt_year=acts[i][1],
                    available=available,
                )
                yield q, obs, truth


def decode(q, pack):
    return resolve(pack, q["event"], q["action"], q["worker"])


def measure():
    scores = defaultdict(Counter)
    transitions = defaultdict(Counter)
    breakdown = defaultdict(lambda: defaultdict(Counter))
    examples = {}
    cohorts = Counter()
    seen = set()
    repairs = Counter()
    with open("world/whole-results.jsonl", "w") as out:
        for q, packets, truth in generate():
            assert q["event"] not in seen
            seen.add(q["event"])
            assert len(packets["intact"]) - len(packets["lost"]) == int(
                truth["sibling"]
            )
            assert not set(packets["lost"]) - set(packets["intact"])
            assert all(
                sum(u != v for u, v in zip(packets["reissue"], packets[k])) == 1
                for k in ["actor", "phase"]
            )
            decisions = {k: decode(q, rows) for k, rows in packets.items()}
            actual = truth["performed"]
            group = (
                "repeat"
                if truth["same_task"]
                else "other_task" if truth["sibling"] else "sole"
            )
            cohorts[group] += 1
            cohorts["true"] += actual
            cohorts["undated"] += truth["receipt_year"] is None
            if truth["sibling"]:
                repairs["returned" if truth["available"] else "unavailable"] += 1
            assert decisions["actor"]["status"] == (
                "unresolved" if actual else "supported"
            )
            assert decisions["phase"]["status"] == "unresolved"
            op = {}
            for k, d in decisions.items():
                if k in ("actor", "phase"):
                    continue
                good = d["status"] == "supported"
                assert d["status"] in ["unresolved", "supported"]
                mark = (
                    ("hit" if actual else "wrong")
                    if good
                    else ("missed" if actual else "withheld")
                )
                roots = [a for a in d["positive"] if a.startswith("A")]
                stray = bool(set(roots) - {truth["actual_root"]})
                scores[k][mark] += 1
                scores[k]["right_with_stray"] += stray and actual
                scores[k]["lucky"] += (
                    good and actual and truth["actual_root"] not in roots
                )
                scores[k]["wrong_source"] += stray
                for field in [q["field"], group]:
                    breakdown[field][k][mark] += 1
                op[k] = mark
            assert op["reissue"] == ("hit" if actual else "withheld")
            if group == "sole":
                assert op["lost"] == op["intact"]
            for k, mark in op.items():
                transitions[k][op["lost"] + "->" + mark] += 1
            for kind, yes in [
                ("dated collision", op["lost"] == "wrong" and op["year"] == "withheld"),
                ("undated collision", op["year"] == "wrong"),
                (
                    "missing genuine receipt",
                    op["lost"] == "hit" and op["strict"] == "missed",
                ),
                ("field control", group == "sole" and actual),
            ]:
                if yes and kind not in examples:
                    examples[kind] = dict(
                        claim=q,
                        condition=kind,
                        visible=[dict(asdict(f)) for f in packets["lost"]],
                        outcomes=op,
                    )
            out.write(
                json.dumps(
                    dict(
                        w=q["worker"],
                        event=q["event"],
                        field=q["field"],
                        group=group,
                        actual=actual,
                        outcomes=op,
                    ),
                    separators=(",", ":"),
                )
                + "\n"
            )
    assert len(seen) == 15000 and all(
        sum(d[k] for k in ["hit", "wrong", "missed", "withheld"]) == 15000
        for d in scores.values()
    )
    data = dict(
        scores=scores,
        vs_lost=transitions,
        breakdown=breakdown,
        cohorts=cohorts,
        reissue=repairs,
    )
    Path("world/whole.json").write_text(json.dumps(data, indent=2))
    Path("world/whole-examples.json").write_text(
        json.dumps(examples, indent=2, ensure_ascii=False)
    )
    print(cohorts, repairs)
    for k, s in scores.items():
        print(k, dict(s))


if __name__ == "__main__":
    measure()
