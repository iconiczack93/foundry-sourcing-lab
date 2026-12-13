import json, gzip, hashlib
from pathlib import Path
from collections import Counter, defaultdict


def key(s, n):
    return int.from_bytes(hashlib.sha256(s.encode()).digest()[:8], "big") % n


result = Counter()
group = defaultdict(Counter)
with gzip.open("world/truth.jsonl.gz") as inp, open("world/whole-results.jsonl") as ans:
    for row in map(json.loads, inp):
        h = row["history"]
        for j in h:
            old = json.loads(next(ans))
            assert old["event"] == j["id"]
            dates = [
                a
                for a in h
                if j["employer"] == a["employer"]
                and j["verb"] == a["verb"]
                and a["performer"] == row["worker"]
            ]

            def stamp(a):
                return (
                    None
                    if key("date/" + a["id"], 3) == 0
                    else a["year"] + int(key("late/" + a["id"], 4) == 0)
                )

            label = any(stamp(a) in (None, j["year"]) for a in dates)
            mark = (
                ("hit" if old["actual"] else "wrong")
                if label
                else ("missed" if old["actual"] else "withheld")
            )
            tag = old["outcomes"]["year"] + "->" + mark
            result[tag] += 1
            group[j["setting"]][tag] += 1
assert sum(result.values()) == 15000
Path("world/late.json").write_text(
    json.dumps(dict(total=result, field=group), indent=2)
)
print(result)
