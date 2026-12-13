"""Single structured reader. Reads only claim and the displayed evidence, never the generator or truth file."""

import json, sys, gzip
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from credit import Fact, resolve


def decide(claim, records):
    facts = [
        Fact(**{k: v for k, v in row.items() if k not in ("dated", "decoration")})
        for row in records
    ]
    return resolve(facts, claim["event"], claim["task"], claim["worker"])


if __name__ == "__main__":
    with gzip.open("world/packets.jsonl.gz") as stream, open(
        "world/answers.jsonl", "w"
    ) as out:
        for n, line in enumerate(stream, 1):
            v = json.loads(line)
            assert set(v) == {"condition", "claim", "records"}
            assert set(v["claim"]) == {
                "worker",
                "event",
                "task",
                "issuer",
                "year",
                "site",
                "field",
            }
            assert all(
                set(f)
                == {
                    "root",
                    "issuer",
                    "ref",
                    "kind",
                    "event",
                    "action",
                    "person",
                    "phase",
                    "decoration",
                    "dated",
                }
                for f in v["records"]
            )
            r = decide(v["claim"], v["records"])
            out.write(
                json.dumps(
                    dict(worker=v["claim"]["worker"], condition=v["condition"], **r),
                    separators=(",", ":"),
                )
                + "\n"
            )
        print("packets read", n)
