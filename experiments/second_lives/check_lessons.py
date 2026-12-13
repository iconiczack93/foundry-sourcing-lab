from credit import Fact as F, resolve, first_bet
from dataclasses import replace as edit

A = F("operator note", "north", "2", "performed", "E1", "fit", "Q7", "delivery")


def rv(*rows, person="Q7", action="fit", phase="delivery", skip=None):
    return resolve(rows, "E1", action, person, phase, skip)


def verdict(*rows, **kw):
    return rv(*rows, **kw)["status"]


def days(d, result=9, binding=True):
    return first_bet(binding, d, result)


cases = []


def check(lens, condition, expect, got):
    assert got == expect, (lens, condition, expect, got)
    cases.append(dict(lens=lens, change=condition, expected=expect, observed=got))


copy = edit(A, decoration="Copied to a second news site")
m = edit(A, root="launch poster", kind="press")
check("reporting", "One copy added", 1, len(rv(A, copy)["positive"]))
check(
    "reporting",
    "Remove the origin with all copies",
    "unresolved",
    verdict(A, copy, m, skip=A.root),
)
check(
    "reporting",
    "Give the employer an award",
    "supported",
    verdict(edit(A, decoration="prize-winning employer")),
)
check("reporting", "Change the actor", "unresolved", verdict(edit(A, person="U4")))
check(
    "reporting",
    "Check new actor",
    "supported",
    verdict(edit(A, person="U4"), person="U4"),
)
check(
    "reporting",
    "Copy with changed content",
    [A.root],
    rv(A, edit(copy, person="U4"))["malformed"],
)
denial = edit(A, kind="denied", root="worker statement")
check("contradiction", "Matching denial", "conflict", verdict(A, denial))
check(
    "contradiction",
    "Denial against a different job",
    "supported",
    verdict(A, edit(denial, event="E2")),
)
check(
    "contradiction",
    "Denial with an earlier plan",
    "contradicted",
    verdict(edit(A, kind="plan"), denial),
)
check(
    "contradiction",
    "Approval and execution coexist",
    "supported",
    verdict(A, edit(A, root="signoff", kind="approval")),
)
check("early bets", "Deposit before trial result", "before", days(3))
check("early bets", "Move to day of result", "unresolved", days(9))
check("early bets", "Different result day, same order", "before", days(3, 10))
check("early bets", "A nonbinding option", "unresolved", days(3, binding=False))
check(
    "early bets",
    "Pilot offered as proof of scale",
    "unresolved",
    verdict(edit(A, phase="pilot")),
)
T = edit(A, event="")
I = F("ledger", "north", "2", "index", "E1")
J = edit(I, root="second ledger", event="E2")
check("network", "Split facts with a scoped key", "supported", verdict(T, I))
check("network", "Same key reused locally", "unresolved", verdict(T, I, J))
check(
    "network",
    "Same number in another company",
    "supported",
    verdict(T, I, edit(J, issuer="south")),
)
check(
    "network",
    "Team member presents the result",
    "unresolved",
    verdict(edit(A, kind="member"), edit(m, kind="presentation")),
)
check(
    "network",
    "Two direct participants",
    "supported",
    verdict(A, edit(A, root="second worker", person="R6")),
)
check(
    "hindsight",
    "Good outcome alone cannot prove cause",
    "unresolved",
    verdict(A, edit(m, kind="outcome", action="cause"), action="cause"),
)
check(
    "hindsight",
    "The result turns out badly",
    "supported",
    verdict(A, edit(m, kind="outcome", decoration="failure")),
)
check(
    "hindsight",
    "Actual causal test instead of a slogan",
    "supported",
    verdict(A, edit(m, kind="performed", action="cause"), action="cause"),
)
check(
    "hindsight",
    "A different article layout",
    "supported",
    verdict(edit(A, decoration="bulleted list")),
)
check(
    "limit",
    "The only direct source is false and trusted",
    "supported",
    verdict(edit(A, root="false report")),
)
assert len(cases) == 25
print("24 controlled contrasts and one false-record limit checked.")
