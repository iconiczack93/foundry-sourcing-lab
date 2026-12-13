"""Direct logical recount, separate from generation and the attribution code."""

from pathlib import Path
from hashlib import sha256
from collections import Counter, defaultdict
import gzip, json


def bit(s, n):
    return int.from_bytes(sha256(s.encode()).digest()[0:8], "big") % n


def check():
    totals = defaultdict(Counter)
    pairs = defaultdict(Counter)
    sub = defaultdict(lambda: defaultdict(Counter))
    edge = Counter()
    uniques = set()
    mx = 0
    with gzip.open("world/truth.jsonl.gz") as inp, open(
        "world/whole-results.jsonl"
    ) as chk:
        for case in map(json.loads, inp):
            h = case["history"]
            w = case["worker"]
            for i, j in enumerate(h):
                t = json.loads(next(chk))
                q = j["id"]
                assert q not in uniques
                uniques.add(q)
                assert (t["w"], t["event"], t["field"], t["actual"]) == (
                    w,
                    q,
                    j["setting"],
                    j["mode"] == "delivery",
                )
                pos = j["performer"] == w
                match = [a for a in h if a["employer"] == j["employer"]]
                rs = [
                    a
                    for a in match
                    if a["verb"] == j["verb"] and a["mode"] == "delivery"
                ]
                present = [a for a in rs if bit("date/" + a["id"], 3)]
                exact = [a for a in rs if a == j]
                vv = {
                    "lost": rs,
                    "intact": rs if len(match) == 1 else [],
                    "year": [a for a in rs if a == j or a not in present],
                    "strict": [a for a in present if a == j],
                    "partial": (
                        exact
                        if bit("issuer/" + w + "/" + j["employer"], 2) == 0
                        else rs
                    ),
                    "reissue": exact,
                }
                if t["group"] == "sole":
                    assert len(match) == 1
                elif t["group"] == "repeat":
                    assert len(match) == 2 and all(
                        a["verb"] == j["verb"] for a in match
                    )
                else:
                    assert len(match) == 2 and any(
                        a["verb"] != j["verb"] for a in match
                    )
                for k, data in vv.items():
                    v = (
                        ("hit" if pos else "wrong")
                        if data
                        else ("missed" if pos else "withheld")
                    )
                    assert t["outcomes"][k] == v
                    c = totals[k]
                    c[v] += 1
                    stray = any(a != j for a in data)
                    c["wrong_source"] += stray
                    c["lucky"] += pos and bool(data) and j not in data
                    c["right_with_stray"] += pos and stray
                    pairs[k][t["outcomes"]["lost"] + "->" + v] += 1
                    for g in [j["setting"], t["group"]]:
                        sub[g][k][v] += 1
                if t["outcomes"]["lost"] == "wrong":
                    edge["same_task"] += t["group"] == "repeat"
                    edge["share_site"] += len(set(a["site"] for a in match)) == 1
                    edge["future"] += any(a["year"] > j["year"] for a in rs)
                if t["outcomes"]["year"] == "wrong":
                    edge["remain_undated"] += 1
                if (
                    t["outcomes"]["year"] == "hit"
                    and t["outcomes"]["strict"] == "missed"
                ):
                    edge["removed_valid"] += 1
                if t["outcomes"]["lost"] == "hit" and any(a != j for a in vv["lost"]):
                    edge["extra"] += 1
        assert not chk.read()
    data = json.loads(Path("world/whole.json").read_text())
    assert len(uniques) == 15000
    assert (
        totals == data["scores"]
        and pairs == data["vs_lost"]
        and sub == data["breakdown"]
    )
    out = dict(
        distinct_events=len(uniques),
        states_checked=len(uniques) * len(totals),
        observations=edge,
    )
    print(out)
    Path("tests/whole-checked.json").write_text(json.dumps(out, indent=2))


if __name__ == "__main__":
    check()
