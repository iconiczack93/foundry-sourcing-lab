"""Owner truth, never agreement with a procedure. Denominator = owner available."""
from collections import Counter
from errata import METHODS, v5
from generate import GROUPS, PER_GROUP


def outcome(owner, chosen):
    if chosen is None:
        return "holds"
    return "correct" if chosen == owner else "wrong"


def metrics(rows):
    present = sum(row["owner"] is not None for row in rows)
    answer = dict(n=len(rows), present=present, arms={})
    for arm in METHODS:
        c = Counter(outcome(r["owner"], r["choices"][arm]) for r in rows)
        links = c["wrong"] + c["correct"]
        answer["arms"][arm] = {
            "correct": c["correct"], "false_links": c["wrong"], "holds": c["holds"],
            "recall_pct": round(c["correct"] * 100 / present, 2) if present else None,
            "precision_pct": round(c["correct"] * 100 / links, 2) if links else None}
    return answer


def grade(cases, forecasts, key):
    require = v5.require
    require(set(cases) == set(forecasts) == set(key), "case set mismatch")
    require(Counter(k["family"] for k in key.values()) == Counter({g: PER_GROUP for g in GROUPS}),
            "wrong distribution")
    transitions, rows, deltas = Counter(), [], {}
    for cid, spec in sorted(key.items()):
        visible = {p["id"] for p in cases[cid]["case"]["profiles"]}
        truth = spec["owner"]
        require((truth is None) == (spec["family"] == "absent"), "unmarked absence")
        require(truth is None or truth in visible, "owner not listed")
        picks = forecasts[cid]["choices"]
        require(picks.keys() == set(METHODS) and all(p is None or p in visible for p in picks.values()),
                "invalid prediction")
        rows.append({"wrong_publishers": spec["wrong_publishers"], "owner": truth, "choices": picks, "family": spec["family"]})
        old, new = [outcome(truth, picks[m]) for m in ("namesakes", "errata")]
        transitions[old+"->"+new] += 1
        if picks["namesakes"] != picks["errata"]:
            deltas[cid] = old+"->"+new
    by_group = {g: metrics([r for r in rows if r["family"] == g]) for g in GROUPS}
    total = metrics(rows)
    hidden = metrics([r for r in rows if r["family"] in (
        "copied_error", "rewritten_copy", "two_with_copies", "absent", "copied_truth", "partial_disclosure")])
    many = metrics([r for r in rows if r["wrong_publishers"] >= 2])
    before, after = (total["arms"][m] for m in ("namesakes", "errata"))
    objectives = {
        "half_wrong": before["false_links"] > 0 and 2 * after["false_links"] <= before["false_links"],
        "recall_budget": 100 * (before["correct"] - after["correct"]) <= 5 * total["present"],
        "copy_value": hidden["arms"]["errata"]["false_links"] < hidden["arms"]["two_only"]["false_links"]}
    return {"overall": total, "hidden_copies": hidden, "multi_error": many,
            "cohorts": by_group, "transitions": dict(transitions), "changed": deltas,
            "objectives": objectives, "target_met": all(objectives.values())}

