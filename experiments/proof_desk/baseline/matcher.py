"""Corroborator v5. Synthetic slots, no live adapters. A null selection means hold."""
from __future__ import annotations

import hashlib
import json
import re
from dataclasses import asdict, dataclass
from datetime import date
from graphlib import CycleError, TopologicalSorter
from pathlib import Path

from previous import unique

DIRECT = ("card", "return")
MAX_DOCUMENTS = 256
MAX_PROFILES = 128
MAX_CLAIMS = 2048
MAX_BYTES = 4 * 1024 * 1024


class Invalid(ValueError):
    """A fixture cannot be evaluated safely."""


def require(check, reason):
    if not check:
        raise Invalid(reason)


def _object(pairs):
    obj = {}
    for k, v in pairs:
        require(k not in obj, "duplicate JSON member")
        obj[k] = v
    return obj


def load(path):
    with Path(path).open("rb") as stream:
        raw = stream.read(MAX_BYTES + 1)
    require(len(raw) <= MAX_BYTES, "file too large")
    try:
        return json.loads(raw.decode("utf-8"), object_pairs_hook=_object)
    except (UnicodeError, json.JSONDecodeError, RecursionError, ValueError) as err:
        if isinstance(err, Invalid):
            raise
        raise Invalid("invalid JSON") from err


def _schema(record, keys):
    require(type(record) is dict and set(record) == set(keys.split()), "unexpected fields")


def _list(items, limit):
    require(type(items) is list and len(items) <= limit, "invalid collection")
    return items


def _token(value, prefix):
    require(type(value) is str and re.fullmatch(prefix + "[1-9][0-9]{0,8}", value),
            "expected synthetic " + prefix + " identifier")
    return value


def _day(value, optional=False):
    if optional and value is None:
        return None
    require(type(value) is str and re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", value),
            "invalid date")
    try:
        return date.fromisoformat(value)
    except ValueError as err:
        raise Invalid("invalid calendar day") from err


def _lineage(sources):
    parents = {}
    for row in _list(sources, MAX_DOCUMENTS):
        _schema(row, "id parents")
        sid = _token(row["id"], "s")
        require(sid not in parents, "duplicate source")
        deps = [_token(d, "s") for d in _list(row["parents"], MAX_DOCUMENTS)]
        require(len(deps) == len(set(deps)), "repeated parent")
        parents[sid] = set(deps)
    require(all(p <= parents.keys() for p in parents.values()), "missing source parent")
    try:
        order = list(TopologicalSorter(parents).static_order())
    except CycleError as err:
        raise Invalid("cyclic ancestry") from err
    roots = {}
    for sid in order:
        deps = parents[sid]
        roots[sid] = set().union(*(roots[p] for p in deps)) if deps else {sid}
    return roots


@dataclass(frozen=True, order=True)
class Edge:
    source: str
    subject: str
    profile: str
    kind: str
    # The input dates are part of the diagnostic proof, not profile attributes.
    start: str
    end: str

    @property
    def certain(self):
        return bool(self.start)


def _parse(case):
    _schema(case, "target as_of profiles sources claims")
    target = _token(case["target"], "t")
    day = _day(case["as_of"])
    qualified = {}
    for row in _list(case["profiles"], MAX_PROFILES):
        _schema(row, "id qualified")
        pid = _token(row["id"], "p")
        require(type(row["qualified"]) is bool, "invalid preliminary flag")
        require(pid not in qualified, "duplicate profile")
        qualified[pid] = row["qualified"]
    roots = _lineage(case["sources"])
    active = set()
    for row in _list(case["claims"], MAX_CLAIMS):
        _schema(row, "source subject profile kind start end")
        sid, sub, pid = (_token(row[k], p) for k, p in
                         (("source", "s"), ("subject", "t"), ("profile", "p")))
        require(sid in roots and pid in qualified, "dangling assertion")
        kind = row["kind"]
        require(kind in (*DIRECT, "mention", "deny"), "unknown assertion")
        start, end = _day(row["start"], True), _day(row["end"], True)
        require(not (start and end and start > end), "reversed interval")
        if (end and end < day) or (start and start > day):
            continue
        active.add(Edge(sid, sub, pid, kind, row["start"] or "", row["end"] or ""))
    return target, qualified, roots, sorted(active)


def _previous(qualified):
    hits = [{"slug": p} for p, ok in qualified.items() if ok]
    status = unique(hits, set(qualified), set())
    return {"selected": hits[0]["slug"] if status == "resolved" else None, "reason": status}


def evaluate(case):
    """Return terminal checks and an auditable origin-erasure certificate.

    The comparator sees identical preliminary alternatives and qualified hits.
    Evidence is inspected as a single complete local contest, never across cases.
    No input row identifiers, rankings or category labels are used as tie breakers.
    """
    target, qualified, roots, active = _parse(case)
    canonical = json.dumps(case, ensure_ascii=True, sort_keys=True, separators=(",", ":"))
    result = {"input_sha256": hashlib.sha256(canonical.encode()).hexdigest(),
              "before": _previous(qualified), "direct_only": None,
              "after": {"selected": None, "reason": "no_current_binding"},
              "proof": {}, "bindings": [], "conflicts": [], "shared_roots": [], "survives_without": {}}

    def hold(reason, edges=()):
        result["after"]["reason"] = reason
        result["conflicts"] = [asdict(e) for e in sorted(set(edges))]
        return result

    bindings = [e for e in active if e.kind in DIRECT and e.subject == target]
    result["bindings"] = [asdict(e) for e in bindings]
    supported = {e.profile for e in bindings if e.certain}
    # An undated rival may contradict. An undated ally cannot corroborate.
    if not supported:
        return hold("unknown_start" if bindings else "no_current_binding", bindings)
    if len({e.profile for e in bindings}) > 1:
        return hold("competing_binding", bindings)
    winner, = supported
    conflicts = [e for e in active if e.profile == winner and (
        (e.kind in DIRECT and e.subject != target) or
        (e.kind == "deny" and e.subject == target))]
    if conflicts:
        return hold("denied_or_shared", conflicts)
    if not qualified[winner]:
        return hold("preliminary_check_failed")
    result["direct_only"] = winner
    proof = sorted({e.source for e in bindings if e.certain})
    result["proof"] = {s: sorted(roots[s]) for s in proof}
    # Any bad source contaminates all downstream copies. A single erasure
    # destroys every path iff its origin occurs in every support set.
    shared = set.intersection(*(roots[s] for s in proof))
    result["shared_roots"] = sorted(shared)
    for root in sorted(set.union(*(roots[s] for s in proof))):
        result["survives_without"][root] = next((s for s in proof if root not in roots[s]), None)
    if shared:
        return hold("single_origin_can_erase_every_proof")
    result["after"] = {"selected": winner, "reason": "survives_each_origin"}
    return result


def predict(cases):
    require(type(cases) is dict and 0 < len(cases) <= 1000, "invalid pack")
    # All-or-nothing output. A malformed case must never silently leave the trial.
    return {_token(key, "c"): evaluate(row) for key, row in sorted(cases.items())}


def main():
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pack", help="JSON pack of synthetic cases")
    args = parser.parse_args()
    try:
        output = predict(load(args.pack))
    except (Invalid, OSError):
        parser.exit(2, "Invalid or unreadable synthetic pack. No predictions issued.\n")
    print(json.dumps(output, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
