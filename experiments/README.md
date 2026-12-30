# Proof Run v1 “Offline Replay”

**A missing line can put the right worker on the wrong job.** A second assignment at the same company may reuse the same ticket number. Delete its index entry and a receipt for that assignment can suddenly look like unique proof of the first one.

## Run it

From the repository root, use Python 3 with assertions enabled. The published replay was tested with Python 3.14 and uses only the standard library.

```sh
python3 -IB experiments/replay.py
```

[The runner](replay.py) copies a fixed set of sources to a temporary folder, generates its own examples, runs the checks and removes the folder on exit. It needs no network connection or account. It exits with a nonzero status if a check fails. Run this entry point to keep generated files out of your checkout.

## What to look for

**Second Lives** creates 3,000 fictional histories with five assignments each. The same 15,000 assignments are checked under different evidence conditions. A wrong credit assigns work to someone who did not perform it. A miss leaves a genuine contribution unsupported.

| Evidence available | Wrong credits | Missed contributions |
|---|---:|---:|
| One line missing from the index | 939 | 0 |
| Reject dates that disagree, accept missing dates | 325 | 0 |
| Require a matching date | 0 | 1,849 |
| Exact event references on the receipts | 0 | 0 |

A stricter date rule removes errors at a cost. Reissuing receipts with the right event ID works perfectly here because the generator knows every assignment. Real records may lack a reliable ID. These numbers describe one fixed simulation and give no estimate of real hiring accuracy.

- [Exact Part](second_lives/credit.py) matches the actor, action, event and phase. Copies from the same origin count once. A fabricated direct statement can still fool it.
- [The first recount](second_lives/tests/recount.py) checks 39,000 packets across 13 edits. The reader uses structured fields. It never interprets the decorative prose.
- [The assignment recount](second_lives/tests/whole_recount.py) checks six conditions across all 15,000 assignments, including partial repair and an intact index. This follow-up reuses the same simulated histories.

**Switchyard** asks which crew did the work. If exactly three crews must each perform one duty, knowing who checked and approved can identify the performer. Add an unlisted crew and that conclusion can disappear.

- [The solver](switchyard/switchyard.py) enumerates possible assignments. [The controls](switchyard/controls.py) compare it with a separate calculation across 686 configurations. In 6,000 test orders, all 637 extra assignments became uncertain when a fourth crew could be missing from a partial list.
- [Loose Slip](switchyard/loose_slip.py) tests what changes when one source is wrong. Removing just one copy misses 17 false assignments. Sensitivity alone is a poor reason to reject a claim.
- [On Site](on_site/controls.py) uses ten short, invented examples. Alder, Beacon and Copper are crew labels. Verifying an action disqualifies a crew from performing it only when the duties explicitly have to be separate. A human supplies the tags.

**Forge Review** checks whether a change lost any prior successes. Its [25 tests](../skills/forge-review/scripts/) include swapped readers, duplicate identifiers, missing outcomes and tied totals hiding a loss. The [usage guide](../skills/forge-review/references/usage.md) has a small example and explains the return codes.

```sh
python3 -IB -m unittest discover -s skills/forge-review/scripts -q
python3 -IB skills/forge-review/scripts/forge.py bounds 18 8 5 7 5 5
```

The bounds example allows zero or one lost hit even though total hits increased from five to seven. Individual paired observations are needed to tell which happened.

**Corroborator v6 "Errata" & v7 "Proof Desk"** ([`proof_desk/`](proof_desk/README.md)) extend the synthetic triangulation tests with copy-chain hitting-set analysis (`errata.py`), a non-destructive review flagger (`guard.py`), and review-queue prioritization (`priority.py`, `world.py`, `score.py`) across regular shifts, frequent reprints, and desk swaps. All 31 offline tests use only the standard library:

```sh
python3 -IB -m unittest discover -s experiments/proof_desk -p "test_*.py" -v
```
