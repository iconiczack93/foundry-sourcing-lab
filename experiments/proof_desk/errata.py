"""Decision functions for invented, fully scoped rosters. No source or service adapters."""
from __future__ import annotations

from graphlib import TopologicalSorter
from itertools import combinations
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent / "baseline"))
import matcher as v5
sys.path.pop(0)

METHODS = ("namesakes", "copy_only", "two_only", "strict", "errata", "hold_all")


def cover(paths, budget=2):
    """Return one set touching all paths within the budget, or None.

    Every cover must hit the first path. With one deletion left, its only
    possible choices are in the intersection of all paths not hit yet.
    """
    rows = sorted(set(map(frozenset, paths)), key=lambda x: (len(x), sorted(x)))
    if not rows:
        return ()
    common = frozenset.intersection(*rows)
    if common:
        return (min(common),)
    if budget == 2:
        for a in sorted(rows[0]):
            rest = [r for r in rows if a not in r]
            choices = frozenset.intersection(*rest)
            if choices:
                return (a, min(choices))
    return None


def ancestry(sources, cells):
    """Possible common cause from context only. Never query owner or label fields."""
    graph = {r["id"]: r["parents"] for r in sources}
    v5.require(type(cells) is dict and cells.keys() == graph.keys(), "context coverage")
    marks = {}
    leader = {s: s for s in graph}

    def root(s):
        while leader[s] != s:
            leader[s] = leader[leader[s]]
            s = leader[s]
        return s

    for s, row in cells.items():
        v5.require(type(row) is list and len(row) == 12, "12 ancillary cells required")
        v5.require(all(x is None or (type(x) is int and 0 <= x <= 24) for x in row),
                   "invalid ancillary value")
        marks[s] = {(i, x) for i, x in enumerate(row) if x}
    joins = []
    for a, b in combinations(sorted(graph), 2):
        overlap = marks[a] & marks[b]
        if len(overlap) >= 2:
            x, y = sorted((root(a), root(b)))
            leader[y] = x
            joins.append([a, b, len(overlap)])
    dependencies = {}
    for s in TopologicalSorter(graph).static_order():
        inherited = set().union(*(dependencies[p] for p in graph[s]))
        # Derived reports keep every original dependency. A reporting family
        # adds a possible common failure. It cannot erase a declared one.
        dependencies[s] = inherited | {root(s)}
    return dependencies, joins


def decide(target, eligible, active, paths, budget, veto_all):
    by_profile = {}
    unknown = set()
    veto = set()
    for e in active:
        if e.kind in v5.DIRECT:
            if e.subject != target:
                veto.add(e.profile)
            elif not e.certain:
                unknown.add(e.profile)
            else:
                by_profile.setdefault(e.profile, set()).add(e.source)
        elif e.kind == "deny" and e.subject == target:
            veto.add(e.profile)
    checks = {}
    winners = []
    for pid, docs in sorted(by_profile.items()):
        outage = cover([paths[s] for s in docs], budget)
        others = [paths[s] for p, refs in by_profile.items() if p != pid for s in refs]
        explanation = cover(others, budget)
        if not eligible[pid]:
            reason = "ineligible"
        elif pid in veto:
            reason = "denied_or_shared"
        elif unknown - {pid} or (veto_all and others):
            reason = "disputed"
        elif outage is not None:
            reason = "fragile"
        elif explanation is None:
            reason = "unexplained_dissent"
        else:
            reason = "survives"
            winners.append(pid)
        checks[pid] = {"reason": reason, "erasable_by": outage, "rival_cut": explanation}
    v5.require(len(winners) <= 1, "inconsistent proof")
    return (winners[0] if winners else None), checks


def examine(row):
    v5._schema(row, "case context")
    base = row["case"]
    original = v5.evaluate(base)
    target, eligible, declared, active = v5._parse(base)
    inferred, joins = ancestry(base["sources"], row["context"])
    chosen = {"namesakes": original["after"]["selected"], "hold_all": None}
    proof = {}
    for arm, paths, k, veto in (("copy_only", inferred, 1, True),
                                ("two_only", declared, 2, False),
                                ("strict", inferred, 2, True),
                                ("errata", inferred, 2, False)):
        selected, diagnostic = decide(target, eligible, active, paths, k, veto)
        chosen[arm] = selected
        if arm == "errata":
            proof = diagnostic
    return {"choices": chosen, "v5_reason": original["after"]["reason"],
            "inferred_merges": joins, "checks": proof}


def predict(rows):
    v5.require(type(rows) is dict and 0 < len(rows) <= 2000, "invalid cohort")
    return {v5._token(k, "c"): examine(v) for k, v in sorted(rows.items())}
