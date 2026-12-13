"""Forge v1. Offline review of anonymized, already authorized work. No external I/O."""

import argparse
from collections import defaultdict
from hashlib import sha256
import json
from pathlib import Path
import re
import sys

CHANGES = {
    (1, 1, 0): "lost_hits",
    (0, 0, 1): "new_false_positives",
    (1, 0, 1): "recovered_hits",
    (0, 1, 0): "removed_false_positives",
}
KEYS = ("actual", "old", "new")
# Each entry is a prompt for a counterexample, never a recruiting decision.
TESTS = {
    "credit": (
        "Who personally made the decision, and who only reported it?",
        "Keep the work and outcome fixed. Change who made the decision, then change only the layout.",
        "Credit follows the decision maker and stays fixed under reformatting. Silence stays unknown.",
    ),
    "continuity": (
        "Did responsibility end, or did only the title change?",
        "Compare an uninterrupted promotion with a move to a different employer on the same date.",
        "Only the real employer change restarts company tenure. Missing dates stay unresolved.",
    ),
    "coverage": (
        "Which relevant item would be invisible to this source or this cutoff?",
        "Use a known eligible omission alongside a duplicate page and a genuinely new event.",
        "Recover the omission without counting a second page about the same event as new evidence.",
    ),
    "comparison": (
        "Could the headline improve while an earlier success disappears?",
        "Give two versions equal totals but switch one correct positive for a different one. Swap the reader labels separately.",
        "Show the loss and recovery separately. A reader mismatch blocks the comparison.",
    ),
    "evidence": (
        "Does this show an observed result, permission, intention or a negative finding?",
        "Hold the task fixed. Compare a report of completion with a plan and an explicit cancellation.",
        "Only completion establishes the result. A plan leaves the outcome open.",
    ),
    "integrity": (
        "Could the wrong evidence or an incomplete run appear complete?",
        "Change one byte after the input is sealed. Also test valid empty data and a missing terminal receipt.",
        "Detect changed evidence and unfinished work. Distinguish valid zero results from missing data.",
    ),
    "scope": (
        "What exactly did the result establish, and what remains untested?",
        "Keep the evidence fixed and change only an administrative status, a review limit or an unobserved outcome.",
        "The evidence finding holds. Only the affected operational status changes.",
    ),
}


def require(check, message):
    if not check:
        raise ValueError(message)


def field(s):
    return (
        isinstance(s, str)
        and bool(s.strip())
        and s == s.strip()
        and all(c.isprintable() for c in s)
    )


def strict_object(pairs):
    obj = dict(pairs)
    require(len(obj) == len(pairs), "Duplicate JSON field")
    return obj


def read(path):
    return json.loads(
        Path(path).read_text(encoding="utf-8"), object_pairs_hook=strict_object
    )


def digest(path):
    return sha256(Path(path).read_bytes()).hexdigest()


def count(rows):
    totals = dict.fromkeys(CHANGES.values(), 0)
    totals.update(
        unknown=0,
        n=len(rows),
        positives=0,
        negatives=0,
        old_hits=0,
        new_hits=0,
        old_false_positives=0,
        new_total_false_positives=0,
    )
    for a, b, c in rows:
        if None in (a, b, c):
            totals["unknown"] += 1
            continue
        totals["positives" if a else "negatives"] += 1
        totals["old_hits" if a else "old_false_positives"] += b
        totals["new_hits" if a else "new_total_false_positives"] += c
        change = CHANGES.get((a, b, c))
        if change:
            totals[change] += 1
    if totals["lost_hits"] or totals["new_false_positives"]:
        status = "REGRESSION"
    elif totals["unknown"]:
        status = "INCOMPLETE"
    elif totals["recovered_hits"] or totals["removed_false_positives"]:
        status = "GAIN"
    else:
        status = "TIE"
    totals["status"] = status
    return totals


def compare(rows):
    """One reader and one target per call. Unknowns excluded only from complete-pair totals."""
    require(type(rows) is list and rows, "Expected nonempty paired rows")
    groups, seen, all_values = defaultdict(list), set(), []
    for row in rows:
        require(
            type(row) is dict and set(row) == {"id", "group", *KEYS},
            "Invalid record fields",
        )
        require(
            field(row["id"]) and field(row["group"]), "Empty or noncanonical identifier"
        )
        require(row["id"] not in seen, "Duplicate ID, including across groups")
        seen.add(row["id"])
        values = tuple(row[k] for k in KEYS)
        require(
            all(x is None or (type(x) is int and x in (0, 1)) for x in values),
            "Use 0, 1 or null",
        )
        all_values.append(values)
        groups[row["group"]].append(values)
    return dict(
        count(all_values), groups={k: count(g) for k, g in sorted(groups.items())}
    )


def bounds(n, positives, old_hits, new_hits, old_fp, new_fp):
    """Sharp bounds for the same sample with the same reference labels, without paired IDs."""
    items = (n, positives, old_hits, new_hits, old_fp, new_fp)
    require(all(type(i) is int and i >= 0 for i in items) and n > 0, "Invalid counts")
    require(
        max(old_hits, new_hits) <= positives <= n
        and max(old_fp, new_fp) <= n - positives,
        "Incompatible denominators",
    )

    def removed(size, before, after):
        return [max(0, before - after), min(before, size - after)]

    return {
        "scope": "aggregate only",
        "lost_hits": removed(positives, old_hits, new_hits),
        "recovered_hits": removed(positives, new_hits, old_hits),
        "new_false_positives": removed(n - positives, new_fp, old_fp),
        "removed_false_positives": removed(n - positives, old_fp, new_fp),
    }


CONTROLS = {
    "credit": "Keep the individual constant and change the prominence of the employer.",
    "continuity": "Split the same continuous period across two rows.",
    "coverage": "Reorder the same records without changing event identity.",
    "comparison": "Reorder the rows of just one arm. Every paired count must stay fixed.",
    "evidence": "Paraphrase an unchanged result without altering its tense or actor.",
    "integrity": "Repeat with the original bytes and valid terminal record.",
    "scope": "Change formatting while preserving the decision and all underlying facts.",
}


def challenge(topic):
    question, variation, test = TESTS[topic]
    return {
        "risk": topic,
        "question": question,
        "change_one_fact": variation,
        "control": CONTROLS[topic],
        "expected": test,
        "decision": "Investigate a wrong change or a missed change. Missing evidence leaves the check open.",
    }


def scan(log, focus=None):
    # Markers are explicit human/model classifications on rules, not keyword predictions.
    section, active = None, False
    seen = defaultdict(set)
    locations = defaultdict(list)
    for line_no, line in enumerate(log.splitlines(), 1):
        if line.strip() == "## Mistake log":
            active = True
            section = None
        elif line.startswith("## ") or line.startswith("# "):
            active = False
        elif active and line.startswith("### "):
            section = line.strip()
        if active and "<!-- forge:" in line:
            tag = re.search(r"<!-- forge:([a-z]+(?:,[a-z]+)*) -->$", line.strip())
            require(
                section and tag and line.count("<!-- forge:") == 1,
                "Invalid log tag at line %s" % line_no,
            )
            for key in tag.group(1).split(","):
                require(key in TESTS, "Unknown risk tag at line %s" % line_no)
                seen[key].add(section)
                locations[key].append(line_no)
    require(any(seen.values()), "No classified lessons under the mistake log")
    scores = {k: len(seen[k]) for k in sorted(TESTS, key=lambda x: (-len(seen[x]), x))}
    topics = focus or list(scores)[:2]
    require(all(t in TESTS for t in topics), "Unknown focus")
    return {
        "distinct_sections": len(set().union(*seen.values())),
        "sections_per_risk": scores,
        "repeated": [k for k, n in scores.items() if n >= 2],
        "next_checks": [
            dict(challenge(t), recent_log_lines=locations[t][-3:])
            for t in dict.fromkeys(topics)
        ],
    }


def paired(packet):
    """Require named arms of the same reader, cohort and endpoint, then validate each join."""
    require(
        type(packet) is dict and set(packet) == {"old", "new"},
        "Expected named old and new arms",
    )
    left, right = packet["old"], packet["new"]
    for part in (left, right):
        require(
            type(part) is dict
            and set(part) == {"method", "reader", "cohort", "target", "items"},
            "Missing or extra comparison fields",
        )
        require(
            all(field(part[k]) for k in ("method", "reader", "cohort", "target")),
            "Missing comparison label",
        )
        require(
            type(part["items"]) is list and len(part["items"]) > 0, "No observations"
        )
    require(left["method"] != right["method"], "No distinct methods")
    for k in ("reader", "cohort", "target"):
        require(left[k] == right[k], "Different " + k)

    def index(arm):
        result = {}
        for item in arm["items"]:
            require(
                type(item) is dict
                and set(item) == {"id", "group", "actual", "prediction"},
                "Wrong item fields",
            )
            require(
                field(item["id"]) and item["id"] not in result, "Invalid or repeated ID"
            )
            require(
                all(
                    v is None or (type(v) is int and v in (0, 1))
                    for v in (item["actual"], item["prediction"])
                ),
                "Invalid outcome",
            )
            result[item["id"]] = item
        return result

    a, b = index(left), index(right)
    require(a.keys() == b.keys(), "Unpaired IDs")
    rows = []
    for key, before in a.items():
        after = b[key]
        require(
            all(before[f] == after[f] for f in ("group", "actual")),
            "Group or target changed for an item",
        )
        rows.append(
            dict(
                id=key,
                group=before["group"],
                actual=before["actual"],
                old=before["prediction"],
                new=after["prediction"],
            )
        )
    return compare(rows)


def review(note, artifact, packet_path=None):
    required = {
        "risk",
        "claim",
        "alternative",
        "challenge",
        "prediction",
        "observation",
        "limitation",
        "basis",
        "result",
        "artifact_sha256",
    }
    if packet_path is not None:
        required.add("comparison_sha256")
    require(
        type(note) is dict and set(note) == required,
        "Review fields differ from template",
    )
    require(
        all(
            field(v)
            and v.lower() not in {"todo", "tbd", "unknown", "none", "...", "n/a"}
            for v in note.values()
        ),
        "Incomplete review",
    )
    require(
        note["risk"] in TESTS
        and note["basis"] in ("fixture", "replay", "fresh", "inspection"),
        "Unknown risk or evidence basis",
    )
    require(
        note["result"] in ("held", "failed", "unresolved"),
        "Expected held, failed or unresolved",
    )
    require(note["artifact_sha256"] == digest(artifact), "Reviewed file changed")
    require(
        len(
            {
                note[k].casefold()
                for k in ("claim", "alternative", "challenge", "limitation")
            }
        )
        == 4,
        "Specify a distinct alternative, challenge and limitation",
    )
    out = {
        "basis": note["basis"],
        "challenge_result": note["result"],
        "check": challenge(note["risk"]),
    }
    if packet_path is not None:
        require(
            note["comparison_sha256"] == digest(packet_path), "Comparison file changed"
        )
        out["comparison"] = paired(read(packet_path))
    state = out.get("comparison", {}).get("status")
    if note["result"] == "failed" or state == "REGRESSION":
        out["action"] = "INVESTIGATE"
    elif note["result"] == "unresolved" or state == "INCOMPLETE":
        out["action"] = "UNRESOLVED"
    elif state == "TIE":
        out["action"] = "NO DEMONSTRATED GAIN"
    elif note["basis"] == "fresh" and state == "GAIN":
        incomplete_support = any(
            min(g["positives"], g["negatives"]) == 0
            for g in out["comparison"]["groups"].values()
        )
        out["action"] = (
            "LIMIT CLAIM TO TESTED SCOPE"
            if incomplete_support
            else "CHECK AGAINST ORIGINAL SUCCESS CRITERIA"
        )
    else:
        out["action"] = "LIMIT CLAIM TO TESTED SCOPE"
    return out


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    p = sub.add_parser("before")
    p.add_argument("log")
    p.add_argument("risk", nargs="*")
    sub.add_parser("compare").add_argument("packet")
    p = sub.add_parser("bounds")
    p.add_argument("counts", type=int, nargs=6, metavar="N")
    p = sub.add_parser("review")
    p.add_argument("note")
    p.add_argument("artifact")
    p.add_argument("--packet")
    args = parser.parse_args()
    try:
        if args.command == "before":
            result = scan(Path(args.log).read_text(encoding="utf-8"), args.risk)
        elif args.command == "compare":
            result = paired(read(args.packet))
        elif args.command == "bounds":
            result = bounds(*args.counts)
        else:
            result = review(read(args.note), args.artifact, args.packet)
        print(json.dumps(result, indent=2))
    except (ValueError, OSError) as exc:
        print("Cannot verify:", exc, file=sys.stderr)
        return 2
    if result.get("action") in ("INVESTIGATE", "UNRESOLVED") or result.get(
        "status"
    ) in ("REGRESSION", "INCOMPLETE"):
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
