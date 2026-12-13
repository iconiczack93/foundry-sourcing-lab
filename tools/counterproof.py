"""Counterproof v1. Standalone arithmetic check on invented joint counts only.

Frame: two role names mapped to planned (strong yes, other) counts.
Cell: a disjoint group with the same role, primary and second assessment
(Y, N or ?), and two paired prediction transitions. Each reader has one of
keep (yes to yes), drop (yes to no), below (no to no), ? (unpaired).
The frozen rule permits no upward transition. '?' is never a negative.
The second label is supplied only on an eligible matched repeat.
"""
from typing import NamedTuple
from fractions import Fraction


class Cell(NamedTuple):
    role: str
    primary: str
    second: str
    a: str
    b: str
    count: int


def _check(frame, cells):
    if len(frame) != 2:
        raise ValueError("two fixed roles required")
    for role, pair in frame.items():
        if (not isinstance(role, str) or not role.strip() or len(pair) != 2
                or any(type(n) is not int or n < 0 for n in pair) or not sum(pair)):
            raise ValueError("invalid fixed role or denominator")
    seen = set()
    for c in cells:
        if (not isinstance(c, Cell) or c.role not in frame
                or type(c.count) is not int or c.count <= 0
                or c.primary not in ('Y', 'N', '?') or c.second not in ('Y', 'N', '?')
                or any(x not in ('keep', 'drop', 'below', '?') for x in (c.a, c.b))
                or (c.primary == '?' and c.second != '?')):
            raise ValueError("invalid joint counts or transition")
        if c[:-1] in seen:
            raise ValueError("combine identical strata once")
        seen.add(c[:-1])
    for role, expected in frame.items():
        rows = [c for c in cells if c.role == role]
        if (sum(c.count for c in rows) != sum(expected)
                or any(sum(c.count for c in rows if c.primary == label) > limit
                       for label, limit in zip(('Y', 'N'), expected))):
            raise ValueError("fixed role or primary label totals violated")


def _ratio(n, d):
    return Fraction(n, d) if d else None


def _combine(verdicts):
    if 'fail' in verdicts:
        return 'fail'
    return 'pass' if all(v == 'pass' for v in verdicts) else 'inconclusive'


def _read(rows, reader, label):
    def total(mark=None, states=None):
        return sum(c.count for c in rows
                   if (mark is None or getattr(c, label) == mark)
                   and (states is None or getattr(c, reader) in states))

    observed = ('keep', 'drop', 'below')
    y, n = (total(mark, observed) for mark in ('Y', 'N'))
    lost, removed = (total(mark, ('drop',)) for mark in ('Y', 'N'))
    def metrics(states):
        hits, fp = (total(mark, states) for mark in ('Y', 'N'))
        return dict(hits=hits, fp=fp, precision=_ratio(hits, hits + fp),
                    recall=_ratio(hits, y))
    old, new = metrics(('keep', 'drop')), metrics(('keep',))
    base = old['fp']
    reduction = 'inconclusive' if not base else (
        'pass' if 3 * new['fp'] <= 2 * base else 'fail')
    retention = 'inconclusive' if not old['hits'] else ('fail' if lost else 'pass')
    missing = total() - y - n
    return dict(fixed=total(), evaluable=y+n, positives=y, negatives=n,
                missing=missing, missing_label=total('?'), missing_pair=total(None, ('?',)),
                v8=old, v11=new, losses=lost, removed_fp=removed,
                reduction_fraction=_ratio(removed, base),
                retained_fraction=_ratio(new['hits'], old['hits']),
                fp_ceiling=2 * base // 3 if base else None,
                reduction=reduction, retention=retention,
                screen='inconclusive' if missing else _combine((reduction, retention)))


def _section(rows, label):
    readers = {r: _read(rows, r, label) for r in ('a', 'b')}
    return dict(readers=readers,
                screen=_combine([m['screen'] for m in readers.values()]))


def _scope(rows):
    matched = [c for c in rows if c.second != '?']
    return dict(primary=_section(rows, 'primary'),
                matched_primary=_section(matched, 'primary'),
                matched_second=_section(matched, 'second'),
                matched=sum(c.count for c in matched),
                no_repeat=sum(c.count for c in rows if c.second == '?'),
                yes_to_other=sum(c.count for c in matched if c.primary == 'Y' and c.second == 'N'),
                other_to_yes=sum(c.count for c in matched if c.primary == 'N' and c.second == 'Y'))


def check(frame, cells, *, breaches=()):
    """Report arithmetic separately from a conservative integrity hold.

    Caller flags breaches explicitly. Missing a primary label or either reader's
    transition also blocks a clean decision. Repeat absence only limits sensitivity.
    """
    cells = tuple(cells)
    _check(frame, cells)
    overall = _scope(cells)
    reasons = list(breaches)
    if any('?' in (c.primary, c.a, c.b) for c in cells):
        reasons.append('incomplete primary pairs')
    return dict(decision='inconclusive' if reasons else overall['primary']['screen'],
                holds=reasons, overall=overall,
                roles={role: _scope([c for c in cells if c.role == role]) for role in frame})


def fictional():
    # A sparse fictional joint table. No person-level inputs or case labels.
    frame = {'A': (10, 20), 'B': (10, 20)}
    cells = [
        Cell('A', 'Y', 'Y', 'keep', 'keep', 6),
        Cell('A', 'Y', '?', 'below', 'below', 4),
        Cell('A', 'N', 'Y', 'drop', 'keep', 1),
        Cell('A', 'N', 'N', 'drop', 'drop', 1),
        Cell('A', 'N', 'N', 'keep', 'drop', 1),
        Cell('A', 'N', 'N', 'keep', 'keep', 3),
        Cell('A', 'N', '?', 'below', 'below', 14),
        Cell('B', 'Y', '?', 'keep', 'keep', 8),
        Cell('B', 'Y', '?', 'below', 'below', 2),
        Cell('B', 'N', '?', 'below', 'below', 20)]
    return frame, cells


if __name__ == '__main__':
    import json
    print(json.dumps({'example': 'fictional', 'report': check(*fictional())},
                     default=str, indent=2))
