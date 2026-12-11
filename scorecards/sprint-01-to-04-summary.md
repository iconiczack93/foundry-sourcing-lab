# Anonymized Sprint 1-4 Scorecards & Self-Correction Log

All metrics below come from blind, shuffled, full-text challenge packs (10 unseen profiles per pack) graded against private answer keys kept outside this repository.

## Blind Evaluation Scorecard (Packs #1-#3)

| Sprint | Framework | Role Tested | Mode | Surfaced Recall | Drop Rejection | Exact Bucket | Notes |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Sprint #1 | `LOCARD + WITNESS CHAIN v1` ("First Light") | Senior Project Manager | Blind | 8/8 (100%) | 1/2 (50%) | — | 3/3 TOP PICK precision; leaked 1 polished zero-artifact drop |
| Sprint #2 | `LOCARD + WITNESS CHAIN v2` ("Sealed Leak") | Senior Project Manager | Replay (training fit) | — | Sealed zero-artifact leak | — | Added Zero-Residue Floor, Anchor Rule, typed tags, Flags Never Move Buckets |
| Sprint #3 | `LOCARD + WITNESS CHAIN v2` ("Sealed Leak") | Head of Logistics | **Cold out-of-sample** | **5/6 (83.3%)** | **3/4 (75.0%)** | **5/10 (50%)** | 0/3 Strong Matches in TOP PICK; Foundry pre-registered 4 of its 5 misses before seeing grades |
| Sprint #4 | `LOCARD + WITNESS CHAIN v3` ("Wide Net") | Field Marketing Specialist | **Cold out-of-sample** | **4/6 (66.7%)** | **4/4 (100%)** | **6/10 (60%)** | Frozen SHA-256 hash `cffa833a...`; 0/3 Strong Matches in TOP PICK; both pre-registered knife edges (`K1`, `K2`) missed as predicted, triggering v4 **Operator Route**; `K6` exposed dead non-tech `STRICT W3` floor |
| Sprint #5 | `LOCARD + WITNESS CHAIN v4` ("Two Gears") | Cross-Role Holdout (5 Field Mktg + 5 Logistics) | **Cold out-of-sample** | **4/6 (66.7%)** (`4/4` full-text) | **4/4 (100%)** | **7/10 (70%)** | Frozen SHA-256 hash `cf66cb59...`; broke `0%` cold TOP wall (`1/4` Strong in TOP, `1/1` TOP precision via **Operator Route**); Foundry predicted `7/10` exact, `100%` drop rejection, and all 3 exact miss IDs (`C02`, `C06`, `C09`) before grading |
| Sprint #6 | `LOCARD + WITNESS CHAIN v5` ("Loose Threads") | Cross-Role Holdout (5 Field Mktg + 5 Logistics) | **Cold out-of-sample** | **5/6 (83.3%)** | **4/4 (100%)** | **6/10 (60%)** | Frozen SHA-256 hash `57f14ad0...`; extended cold Drop Rejection streak to **12/12 (100%)** and cleared `80%` recall target; matched `6/10` bet; first cold TOP overcall (`C05`, `1/2` TOP precision); v5's 6 new rules moved 0 buckets |
| Sprint #7 | `LOCARD + WITNESS CHAIN v6` ("Load Bearing") | Cross-Role Holdout (5 Field Mktg + 5 Logistics) | **Cold out-of-sample** | **4/6 (66.7%)** | **3/4 (75%)** (`15/16` across P3-P6) | **6/10 (60%)** (`80%` Logistics) | **Broke `0%` cold `BUILT`-gear `TOP PICK` wall** (`C10`, `1/1 = 100%` TOP precision, `6/6 = 100%` cumulative `BUILT` drop rejection); predicted all `4/4` misses with zero flips; caught benign header freeze-hash slip -> strict `FREEZE_START`/`FREEZE_END` in v7 |

## Live `$0` Discovery Scorecard

| Sprint | Play | Target Role | Population Hit Rate | Strict Verified Precision@5 | Verdict |
| --- | --- | --- | --- | --- | --- |
| Sprint #2 | `Credit Line` | Senior PM / Ops | 0/5 (0%) | 0/5 (0%) | **KILLED** for PM/Ops (archived for Scientist at 2/5) |
| Sprint #3 | `Champion Ledger` (ShipBob) | Head of Logistics | **5/5 (100%)** | 2/5 (40%) | **MUTATE ONCE** (stale dates + podcast-only Source B) |
| Sprint #4 | `Champion Ledger · M1` ("Freight Lane") | Head of Logistics | **5/5 (100%)** | **0/5 (0%)** | **KILLED** (`$0` Key B wall + 80% non-US skew on Flexport/ShipBob) |
| Sprint #4 | `Champion Ledger · Smartsheet PM` | Senior PM | **5/5 (100%)** | **0/5 (0%)** | **KILLED** (`20/20` undated pages + `$0` Key B wall) |
| Sprint #5 | `Docket Trail` / `Roll Call` / State Rosters | Head of Logistics | `0/20` · `3/20` (3-key gate) | *Not built (killed at gate)* | **KILLED AT GATE** (zero wasted code; federal records split titles from US cities) |
| Sprint #6 | `Luma` / `Eventbrite` / `Moves Column` / `Speaker Roster` | Field Mktg / Logistics | `0/20` to `4/20` (3-key gate) | *Not built (killed at gate)* | **KILLED AT GATE** (zero wasted code; 9/9 single-item sources split city/date from title) |
| Sprint #7 | `Dateline Wire` (PR Newswire Personnel) | Logistics / Ops | **1/20 (5%)** strict (`72%` C-suite/Board skew) | *Not built (killed at gate)* | **KILLED AT GATE** (`10/10` non-tech single-item ceiling certified -> pivoting Sprint #8 to **Option B: technical/scientific native artifacts**) |

## Anonymized Self-Correction Log (Pack #6 Cold Misses -> v7 Targets)

| Case | Cold Call vs Truth | Root Cause | v7 Patch & Simplification Target |
| --- | --- | --- | --- |
| C05 (`K7`) | DIG vs Drop | Missing `"influencer"` excluded qualifier leaked through `Lane Ladder` | Add `"influencer"` to fixed excluded event/field qualifiers |
| C04 (`K3`) | DIG vs Strong Match | `Operator Route` passed, then Revenue Tripwire fired on adjective-only boilerplate | Require explicit numeric figure + personal credit verb on Revenue Tripwire |
| C03 (`K1`) | PASS vs Strong Match | Promotion out of lane title broke `W1` and blocked `Post Lift` despite `>=2` Own-Voice event posts | Allow promotion *from* a verified lane title with `>=2` Own-Voice posts (`Post Lift` cold unlock) |
| C09 (`K2`) | PASS vs Strong Match | 3-rung product-brand ladder with G1 customs + G2 forwarding text blocked by `-10%` headcount dip + DUTY rule | Unblock multi-rung product-brand G1+G2 logistics ladders on mild headcount dips |
| Protocol | Freeze-hash mismatch | Header line above `<!-- FREEZE -->` edited after Part 2 | Enforce strict `<!-- FREEZE_START -->` ... `<!-- FREEZE_END -->` markers + final anchored hash check |

## Anonymized Self-Correction Log (Pack #5 Cold Misses -> v6 Targets)

| Case | Cold Call vs Truth | Root Cause | v6 Patch Target |
| --- | --- | --- | --- |
| C05 (`K4`) | TOP vs Borderline | 3-year-old generalist seat + nonprofit 5k cleared `Operator Route` without recency/commercial check | **Operator Route** recency & commercial-lane guard |
| C07 (`K2`) | DIG vs Strong Match | `Seat Stitch` required a counted `$`/`%` delta despite 4 distinct startup physical systems + hard SLA/regulatory proof | **Multi-System Operational Proof** substitute in `Seat Stitch` |
| C10 (`K1`) | PASS vs Strong Match | 4x-promoted Logistics Director missed `Must-Have Ladder` because top 2 rungs were title-only while lower rungs named international/customs mechanisms | Same-employer lower-rung must-have mechanism pass in `Must-Have Ladder` |
| C03 (`K3`) | DIG vs Strong Match | Named flagship shows lacked numeral count; blind profile had no Social section; calibration flipped Drop vs Strong | Log direction-flip lesson; test `Own-Voice Witness` / `Post Lift` on authored-post holdouts |

## Anonymized Self-Correction Log (Pack #4 Cold Misses -> v5 Targets)

| Case | Cold Call vs Truth | Root Cause | v5 Patch Target |
| --- | --- | --- | --- |
| C02 (`K2`) | PASS vs Strong Match | Thin startup promotion missed: Role Card excluded `"field marketing"` from `Lane Ladder`, `<3m` check hit an internal promotion seat, and authored first-person posts were ignored | Same-employer promotion tenure fix + authored-post corroboration + guarded lane-title handling |
| C06 (`K4`) | PASS vs Strong Match | Thin 5x-promoted startup director missed because `Lane Ladder` is locked off in `BUILT` gear (`STRICT W3` dead for non-tech ops); thin 3PL control `C08` cleanly rejected | Guarded non-technical **Lane Ladder** in `BUILT` gear (`C06` rescued, `C08` still blocked) |
| C09 (`K6`) | DIG vs Strong Match | Surfaced in `DIG`, blocked from `TOP PICK` because `Same-Bullet Mechanism` split same-seat Proof, routing, and multi-country nodes across separate bullets | Guarded **same-seat system merge** in `BUILT` gear |

## Anonymized Self-Correction Log (Pack #3 Cold Misses -> v4 Targets)

| Case | Cold Call vs Truth | Root Cause | v4 Patch Target |
| --- | --- | --- | --- |
| C03 (`K2`) | DIG vs Strong Match | End-to-end trade-show operator with no 0-to-1 build verb | **Operator Route** (ownership + span + scale) |
| C08 (`K1`) | DIG vs Strong Match | Strongest operator missed TOP by one A/B Proof delta despite clear scale anchor | **Operator Route** |
| C09 (`K6`) | PASS vs Strong Match | Title-only event progression with internal promotion (`W1`) killed by dead non-tech `STRICT W3` floor | Non-technical **Zero-Residue Floor** fix |
| C05 (`K5`) | PASS vs Borderline Screen | Rigid 60-month `FAST`-lane cutoff dropped a relevant dormant operator from `DIG` | Softened `FAST`-lane dormant `DIG` edge |

## Anonymized Self-Correction Log (Pack #2 Cold Misses -> v3 Patches)

| Entry | Case | Cold Call vs Truth | Root Cause | v3 Rule Patch |
| --- | --- | --- | --- | --- |
| 12 | C02 | DIG vs Drop | Internship output counted as builder residue | **Intern = Craft** |
| 13 | C05 | PASS vs Strong Match | Rigid 60-month age cutoff erased a career-pause builder | **Dormant Builder Path** + **Repeat Builder clause** |
| 14 | C06 | TOP vs Borderline | TOP checked "built a system" without checking the role's must-have lane | **Must-Have Gate** (from Step 0 **Role Card**) |
| 15 | C08 | DIG vs Strong Match | Un-aged job-overlap tripwire penalized a 7-year-old overlap | **Aged Tripwire** (`<=60` months) |
| 16 | C03 | DIG vs Strong Match | New-node savings misread as inherited rate renegotiation; same-bullet mechanism missed | **Savings Origin Test** + **Same-Bullet Mechanism** |
