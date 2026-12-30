# Corroborator v6 "Errata" / Copy Check & v7 "Proof Desk"

Offline synthetic experiments testing hidden-copy detection, conservative review guards, and review-queue prioritization on top of the Corroborator v5 "Namesakes" baseline matcher. All scenarios are synthetically generated with the Python standard library; no real records, external services, or network calls are used.

## Components

- `baseline/matcher.py`, `baseline/previous.py`: Frozen Corroborator v5 ("Namesakes") reference matcher.
- `errata.py`, `generate.py`, `measure.py`, `demo.py`: Corroborator v6 ("Errata") stress test examining cross-roster copy grouping and minimum hitting-set budgets (`cover`), demonstrating where shared templates suppress true matches.
- `guard.py`: Copy Check — a non-destructive review flagger that preserves baseline selections while surfacing copy-chain conflicts for human inspection.
- `world.py`, `priority.py`, `score.py`: Corroborator v7 ("Proof Desk") — synthetic shift-card and receipt-prioritization benchmark comparing Proof Desk, Copy Check, intake order, and exact random-sample expectation across regular shifts, frequent reprints, and desk-swap regimes.

## Verification

Run all 31 offline unit tests from the repository root:

```sh
python3 -IB -m unittest discover -s experiments/proof_desk -p "test_*.py" -v
```

Run the seven worked examples:

```sh
python3 -B experiments/proof_desk/demo.py
```
