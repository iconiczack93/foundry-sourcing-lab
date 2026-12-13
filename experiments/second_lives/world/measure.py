import json, collections, gzip, hashlib
from pathlib import Path


def gz(fn):
    with gzip.open("world/" + fn + ".jsonl.gz") as f:
        for s in f:
            yield json.loads(s)


def report():
    truth = {r["worker"]: r for r in gz("truth")}
    assert len(truth) == 3000
    labels = json.loads(Path("world/scenarios.json").read_text())
    a = {code: {} for code in labels}
    with open("world/answers.jsonl") as raw:
        for s in raw:
            row = json.loads(s)
            w, k = row["worker"], row["condition"]
            assert w not in a[k] and not row["malformed"]
            a[k][w] = row["status"]
    assert all(set(a[k]) == set(truth) for k in labels)

    def kind(w, z):
        v = truth[w]
        t = v["history"][v["target"]]
        pos = t["performer"] == w
        return {
            "supported": "hit" if pos else "wrong_credit",
            "contradicted": "wrong_exclusion" if pos else "correct_exclusion",
            "conflict": "conflict",
            "unresolved": "open",
        }[z]

    outputs = {}
    for k in a:
        t = collections.Counter()
        for w, z in a[k].items():
            now = kind(w, z)
            was = kind(w, a["file"][w])
            t[now] += 1
            if was != now:
                t["moved"] += 1
            if was in ("hit", "correct_exclusion") and now != was:
                t["lost_correct"] += 1
            if was == "hit" and now != "hit":
                t["lost_hits"] += 1
        counts = {
            f: t[f]
            for f in (
                "hit",
                "correct_exclusion",
                "open",
                "conflict",
                "wrong_credit",
                "wrong_exclusion",
                "moved",
                "lost_correct",
                "lost_hits",
            )
        }
        assert sum(list(counts.values())[:6]) == 3000
        outputs[k] = counts
        print(k, *counts.values())
    assert all(a["file"] == a[k] for k in ["gloss", "outcome", "layout", "parts"])
    assert a["copies"] == a["false"]
    Path("world/results.json").write_text(json.dumps(outputs, indent=2))


if __name__ == "__main__":
    report()
