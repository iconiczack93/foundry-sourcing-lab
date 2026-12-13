"""Exact Part v1. Resolve a specific claim over already tagged event records."""

from collections import defaultdict
from dataclasses import dataclass, field


@dataclass(frozen=True)
class Fact:
    root: str
    issuer: str
    ref: str
    kind: str
    event: str = ""
    action: str = ""
    person: str = ""
    phase: str = ""
    decoration: str = field(default="", compare=False)

    def signature(self):
        return (
            self.issuer,
            self.ref,
            self.kind,
            self.event,
            self.action,
            self.person,
            self.phase,
        )


def resolve(records, event, action, person, phase="delivery", skip=None):
    origins = defaultdict(dict)
    for f in records:
        if not f.root:
            raise ValueError("missing origin")
        if f.root != skip:
            origins[f.root][f.signature()] = f
    # One root is an original statement, not the entire document.
    # Multiple different paraphrases tagged as the same statement require review.
    malformed = sorted(k for k, v in origins.items() if len(v) > 1)
    facts = [next(iter(v.values())) for v in origins.values() if len(v) == 1]
    refs = defaultdict(lambda: defaultdict(set))
    for f in facts:
        if f.kind == "index" and f.issuer and f.ref and f.event:
            refs[f.issuer, f.ref][f.event].add(f.root)
    p, n, amb = set(), set(), set()
    for f in facts:
        if f.kind not in ("performed", "denied") or (f.action, f.person, f.phase) != (
            action,
            person,
            phase,
        ):
            continue
        deps = {f.root}
        if f.event:
            if f.event != event:
                continue
        else:
            options = refs[f.issuer, f.ref]
            if event not in options:
                continue
            if len(options) != 1:
                amb.add(f.root)
                continue
            deps.update(options[event])
        (p if f.kind == "performed" else n).update(deps)
    status = (
        "conflict"
        if p and n
        else "supported" if p else "contradicted" if n else "unresolved"
    )
    return {
        "status": status,
        "positive": sorted(p),
        "negative": sorted(n),
        "ambiguous": sorted(amb),
        "malformed": malformed,
    }


def first_bet(binding, commit, result):
    if not binding or commit is None or result is None or commit == result:
        return "unresolved"
    return "before" if commit < result else "after"
