# Anonymized Sprint 1-4 Scorecards & Self-Correction Log

All metrics below come from blind, shuffled, full-text challenge packs (10 unseen profiles per pack) graded against private answer keys kept outside this repository.

## Blind Evaluation Scorecard (Packs #1-#3)

| Sprint | Framework | Role Tested | Mode | Surfaced Recall | Drop Rejection | Exact Bucket | Notes |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Sprint #1 | `LOCARD + WITNESS CHAIN v1` ("First Light") | Senior Project Manager | Blind | 8/8 (100%) | 1/2 (50%) | — | 3/3 TOP PICK precision; leaked 1 polished zero-artifact drop |
| Sprint #2 | `LOCARD + WITNESS CHAIN v2` ("Sealed Leak") | Senior Project Manager | Replay (training fit) | — | Sealed zero-artifact leak | — | Added Zero-Residue Floor, Anchor Rule, typed tags, Flags Never Move Buckets |
| Sprint #3 | `LOCARD + WITNESS CHAIN v2` ("Sealed Leak") | Head of Logistics | **Cold out-of-sample** | **5/6 (83.3%)** | **3/4 (75.0%)** | **5/10 (50%)** | 0/3 Strong Matches in TOP PICK; Foundry pre-registered 4 of its 5 misses before seeing grades |
| Sprint #4 | `LOCARD + WITNESS CHAIN v3` ("Wide Net") | Field Marketing Specialist | **Cold out-of-sample** | *Grading in progress* | *Grading in progress* | *Grading in progress* | Frozen SHA-256 hash `cffa833a...`; 0 TOP / 4 DIG / 6 PASS submitted cold; pre-registered v4 **Operator Route** if K1 & K2 miss |

## Live `$0` Discovery Scorecard

| Sprint | Play | Target Role | Population Hit Rate | Strict Verified Precision@5 | Verdict |
| --- | --- | --- | --- | --- | --- |
| Sprint #2 | `Credit Line` | Senior PM / Ops | 0/5 (0%) | 0/5 (0%) | **KILLED** for PM/Ops (archived for Scientist at 2/5) |
| Sprint #3 | `Champion Ledger` (ShipBob) | Head of Logistics | **5/5 (100%)** | 2/5 (40%) | **MUTATE ONCE** (stale dates + podcast-only Source B) |
| Sprint #4 | `Champion Ledger · M1` ("Freight Lane") + Smartsheet PM | Head of Logistics / Senior PM | Smartsheet **45% PASS**; ShipBob 35% / Flexport 33% | *Live 5-prospect test in progress* | Testing Visible-Title Exception on Logistics + live 5-prospect test on Smartsheet PM |

## Anonymized Self-Correction Log (Pack #2 Cold Misses -> v3 Patches)

| Entry | Case | Cold Call vs Truth | Root Cause | v3 Rule Patch |
| --- | --- | --- | --- | --- |
| 12 | C02 | DIG vs Drop | Internship output counted as builder residue | **Intern = Craft** |
| 13 | C05 | PASS vs Strong Match | Rigid 60-month age cutoff erased a career-pause builder | **Dormant Builder Path** + **Repeat Builder clause** |
| 14 | C06 | TOP vs Borderline | TOP checked "built a system" without checking the role's must-have lane | **Must-Have Gate** (from Step 0 **Role Card**) |
| 15 | C08 | DIG vs Strong Match | Un-aged job-overlap tripwire penalized a 7-year-old overlap | **Aged Tripwire** (`<=60` months) |
| 16 | C03 | DIG vs Strong Match | New-node savings misread as inherited rate renegotiation; same-bullet mechanism missed | **Savings Origin Test** + **Same-Bullet Mechanism** |
