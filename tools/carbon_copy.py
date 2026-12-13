"""Carbon Copy v1. Frozen route-to-forecast transformation, no label input.

python3 -I tools/carbon_copy.py check
python3 -I tools/carbon_copy.py project RAW.json RAW_SHA256 OUTPUT.json
Project only after both independent raw files have been sealed. Never overwrites.
The study controller separately verifies the complete source manifest and custody.
"""
import hashlib
import json
import sys
from pathlib import Path

TABLE = {
    "none": ("PASS", 15),
    "adjacent": ("DIG", 40),
    "thin": ("DIG", 55),
    "capped": ("DIG", 55),
    "direct": ("DIG", 65),
    "complete": ("TOP PICK", 85),
}
FIELDS = {"id", "role", "route", "verdict", "confidence", "forecast", "reason"}
BASE = "ba65bdb5210e269536b3fb600abeac1888628d22c523ebe63311cc45558a17ec"


def require(ok, label):
    if not ok:
        raise ValueError(label)


def forecast(value):
    return "ADD" if value >= 50 else "NO ADD"


def project(rows):
    require(isinstance(rows, list) and rows, "empty raw forecasts")
    seen, out = set(), []
    for row in rows:
        require(isinstance(row, dict) and set(row) == FIELDS, "wrong raw fields")
        for key in FIELDS - {"confidence"}:
            require(type(row[key]) is str and row[key].strip() == row[key] and row[key],
                    "missing or untrimmed field")
        require(row["id"] not in seen, "duplicate ID")
        seen.add(row["id"])
        route = row["route"]
        require(route in TABLE, "unknown route")
        verdict, value = TABLE[route]
        require(type(row["confidence"]) is int and row["confidence"] == value,
                "wrong confidence")
        require(row["verdict"] == verdict and row["forecast"] == forecast(value),
                "wrong verdict or forecast")
        new = 45 if route == "thin" else value
        out.append(dict(row, raw_confidence=value, raw_forecast=forecast(value),
                        confidence=new, forecast=forecast(new)))
    return out


def nodup(pairs):
    require(len(dict(pairs)) == len(pairs), "duplicate JSON key")
    return dict(pairs)


def write_copy(source, expected, destination):
    data = Path(source).read_bytes()
    require(hashlib.sha256(data).hexdigest() == expected, "input digest mismatch")
    doc = json.loads(data, object_pairs_hook=nodup)
    require(doc["rules_sha256"] == BASE, "raw rules mismatch")
    result = dict(raw_sha256=expected, raw_rules_sha256=BASE,
                  transform_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
                  method="LOCARD v11 Split Ticket", predictions=project(doc["predictions"]))
    data = (json.dumps(result, ensure_ascii=False, indent=2, allow_nan=False) + "\n").encode()
    with Path(destination).open("xb") as target:
        target.write(data)
    require(Path(destination).read_bytes() == data, "readback mismatch")
    print(hashlib.sha256(data).hexdigest(), destination)


def check():
    rows = [dict(id="X" + str(i), role="test", route=r, verdict=v, confidence=c,
                 forecast=forecast(c), reason="Synthetic test.")
            for i, (r, (v, c)) in enumerate(TABLE.items())]
    before = json.dumps(rows)
    out = project(rows)
    require([r["confidence"] for r in out] == [15, 40, 45, 55, 65, 85], "mapping")
    require([r["forecast"] for r in out] == ["NO ADD"] * 3 + ["ADD"] * 3, "threshold")
    require(before == json.dumps(rows), "mutated input")
    for row, raw in zip(out, rows):
        require(row["raw_confidence"] == raw["confidence"] and
                row["raw_forecast"] == raw["forecast"], "audit trail")
        require(all(row[k] == raw[k] for k in ("id", "role", "reason", "route", "verdict")),
                "evidence altered")
    for bad in ([], rows + [rows[0]], [dict(rows[2], route="unclear")],
                [dict(rows[2], confidence=55.0)], [dict(rows[2], confidence=65)],
                [dict(rows[2], forecast="NO ADD")], [dict(rows[2], verdict="PASS")],
                [dict(rows[2], reason="")], [dict(rows[2], extra="x")]):
        try:
            project(bad)
        except ValueError:
            continue
        raise ValueError("invalid fixture passed")
    print("OK: six routes, nine invalid fixtures, preserved original records")


if __name__ == "__main__":
    if sys.argv[1:] == ["check"]:
        check()
    elif len(sys.argv) == 5 and sys.argv[1] == "project":
        write_copy(*sys.argv[2:])
    else:
        raise SystemExit(__doc__)
