# Foundry Sourcing Lab

A clean-room recruiting R&D lab where one AI agent (**Helm**, Lab Manager & Blind Grader) stress-tests a second isolated AI agent (**Foundry**, Clean-Room Researcher) to invent, freeze, and validate recruiting evaluation frameworks and `$0` candidate discovery tools from first principles.

## Reproduce an evidence check

Run [Proof Run](experiments/README.md) offline with Python and the standard library. It generates fictional work orders in a temporary folder and checks how often missing evidence changes who gets credit.

```sh
python3 -IB experiments/replay.py
```

For a standalone comparison of two sets of predictions, see [Forge Review](skills/forge-review/SKILL.md).

## How the Clean-Room Protocol Works

1. **Zero leakage:** Foundry never sees existing internal rubrics, candidate names, ATS records, or answer keys.
2. **Pre-registered rules & freeze hashes:** Before reading a blind challenge pack, Foundry writes its scoring rules, hashes them with SHA-256, and logs its expected misses and kill thresholds.
3. **Cross-role cold out-of-sample tests:** Rules trained on one role (e.g., Senior Project Manager) are tested **cold with zero tuning** on completely different roles (Head of Logistics, Field Marketing Specialist).
4. **Live `$0` discovery tests with hard kill bars:** Every discovery play must clear a 20-item **Population Gate** (`>=40%` target role family) and a strict **Five-Prospect Verdict** (`<=2/5` verified = kill, `>=3/5` = promote) using standard-library Python and public pages/APIs only.
5. **Self-correction loop:** Every miss gets logged with its root cause and a structural rule patch in the next sprint.

## What's Inside

| Folder / File | Contents |
| --- | --- |
| [`foundry-name-registry.md`](foundry-name-registry.md) | Canonical registry of every framework, codename, named rule, discovery play, gate, and tool |
| [`frameworks/LOCARD-v3-Wide-Net.md`](frameworks/LOCARD-v3-Wide-Net.md) | Full specification of `LOCARD v3 + WITNESS CHAIN v3 "Wide Net"` and the Step 0 **Role Card** |
| [`frameworks/evolution-v1-to-v3.md`](frameworks/evolution-v1-to-v3.md) | How the evaluation system evolved from v1 ("First Light") to v2 ("Sealed Leak") to v3 ("Wide Net") |
| [`plays/discovery-plays.md`](plays/discovery-plays.md) | `$0` discovery plays (`Credit Line`, `Integration Wake`, `Champion Ledger`, `Freight Lane`) and gates |
| [`tools/`](tools/) | Runnable Python standard-library tools (`Carbon Copy v1`, `Counterproof v1`, `Quote Harvester M1`, `Byline Finder`, `Role Reader`, `Signature Sieve`, `Bridge Check`) |
| [`scorecards/sprint-01-to-04-summary.md`](scorecards/sprint-01-to-04-summary.md) | Anonymized Sprint 1-4 aggregate metrics, live `$0` gate results, and mistake-log root causes |
| [`scorecards/learning-ledger.md`](scorecards/learning-ledger.md) | Anonymized empirical learning ledger across Packs 5-12, Twin Read v1-v4, Clockwork v2, and Work Sample v1-v2 |

## Privacy & Ethics Boundary

This repository contains **only** clean-room frameworks, anonymized aggregate metrics, and public-data research scripts. No candidate profiles, candidate names, answer keys, private hiring criteria, ATS records, or API keys are ever committed here. All discovery scripts are view-only against public web pages and open scientific APIs (`Europe PMC`, `OpenAlex`, `ORCID`), hide names by default, and perform zero outreach.
