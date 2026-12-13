"""Retrospective cross-tab for this simulated world. No adjustment to any decisions."""

from pathlib import Path
from collections import Counter
import hashlib, gzip, json

read = lambda f: json.loads(Path(f).read_text())
counts = Counter()
example = {}
with gzip.open("world/truth.jsonl.gz") as source, open(
    "world/whole-results.jsonl"
) as detail:
    for person in map(json.loads, source):
        h = person["history"]
        counts["field_changes"] += len({j["setting"] for j in h}) > 1
        counts["pilot"] += any(j["mode"] == "pilot" for j in h)
        counts["delivery"] += any(j["mode"] == "delivery" for j in h)
        counts["promotion"] += any(
            a["role"] != b["role"] and a["employer"] == b["employer"]
            for a, b in zip(h, h[1:])
        )
        for idx, j in enumerate(h):
            row = json.loads(next(detail))
            assert row["event"] == j["id"]
            if row["outcomes"]["lost"] == "wrong":
                pair = [
                    k
                    for k in h
                    if k != j
                    and k["employer"] == j["employer"]
                    and k["performer"] == person["worker"]
                    and k["verb"] == j["verb"]
                ]
                assert len(pair) == 1
                group = (
                    "same_site" if pair[0]["site"] == j["site"] else "different_site"
                ) + ("_undated" if row["outcomes"]["year"] == "wrong" else "_dated")
                counts[group] += 1
                example.setdefault(
                    group,
                    [
                        person["worker"],
                        idx + 1,
                        j["site"],
                        j["year"],
                        pair[0]["site"],
                        pair[0]["year"],
                    ],
                )
            if row["outcomes"]["strict"] == "missed":
                counts[row["group"]] += 1
    assert not detail.read()
assert sum(counts[k] for k in example) == 939 and counts["same_site_undated"] == 61
assert counts["other_task"] + counts["sole"] == 1309 and counts["repeat"] == 540
assert counts["field_changes"] == 1153 and counts["promotion"] == 3000
print(counts, example["same_site_undated"])
Path("tests/site-check.json").write_text(
    json.dumps(dict(counts=counts, examples=example), indent=2)
)
