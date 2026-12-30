"""Review overlay. Never emit an address the pinned baseline did not select."""
from __future__ import annotations
from itertools import combinations
from graphlib import TopologicalSorter
from errata import cover, examine, v5

ARMS = ("namesakes", "errata", "loose", "guard")


def _families(case, cells, documents, dense):
    graph = {r["id"]: r["parents"] for r in case["sources"]}
    # Irrelevant mentions must not be able to bridge two unrelated claimants.
    active = set(documents)
    ordering = list(TopologicalSorter(graph).static_order())
    for s in reversed(ordering):
        if s in active:
            active.update(graph[s])
    edits = {s: {(i, v) for i, v in enumerate(cells[s]) if v} for s in active}
    components = {s: {s} for s in active}
    evidence = []
    for x, y in combinations(sorted(active), 2):
        a, b = edits[x], edits[y]
        both = a & b
        if len(both) < 2 or (dense and 2 * len(both) <= max(len(a), len(b))):
            continue
        evidence.append({"pair": [x, y], "shared_slots": sorted(i+1 for i, _ in both)})
        joined = components[x] | components[y]
        for s in joined:
            components[s] = joined
    ancestry = {}
    for s in ordering:
        if s in active:
            ancestry[s] = {min(components[s])}.union(*(ancestry[p] for p in graph[s]))
    return [ancestry[s] for s in sorted(documents)], evidence


def _size(cut):
    return len(cut) if cut is not None else 3  # 3 stands for at least three


def assess(row):
    v6 = examine(row)  # also validates the complete context and roster
    decision = v5.evaluate(row["case"])
    initial = decision["after"]["selected"]
    selections = {"namesakes": initial, "errata": v6["choices"]["errata"],
                  "loose": initial, "guard": initial}
    audit = {"choices": selections, "action": "prior_hold", "pairs": []}
    if initial is None:
        return audit
    proof = decision["proof"]
    before = cover(proof.values())
    for method in ("loose", "guard"):
        paths, pairs = _families(row["case"], row["context"], proof, method == "guard")
        after = cover(paths)
        if _size(after) < _size(before):
            selections[method] = None
        if method == "guard":
            audit.update(action="keep" if selections[method] else "review",
                         pairs=pairs, cut_before=before, cut_after=after)
    v5.require(selections["guard"] in (None, initial), "new owner not allowed")
    return audit


def predict(rows):
    v5.require(type(rows) is dict and 0 < len(rows) <= 2000, "invalid cohort")
    return {v5._token(k, "c"): assess(v) for k, v in sorted(rows.items())}
