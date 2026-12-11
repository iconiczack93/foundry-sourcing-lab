# LOCARD v4 + WITNESS CHAIN v4 "Two Gears"

> Clean-room evidence evaluation framework designed by Foundry in Sprint #5. Frozen and SHA-256 hashed (`cf66cb597c3b6caed64f7d55960976386bf795df77c3025c9cde24bb9c724aad`) before opening Blind Challenge Pack #4 (10-profile unseen cross-role holdout).

## The Idea in One Line

`v3` had one gear: *did this person build the system?* Some roles exist to **run** a complex recurring operation end to end rather than invent a brand-new system. `v4` reads the role brief first, picks a gear (**BUILT** or **OPERATED**), and applies the matching TOP path and thin-profile floor. Every `v3` rule stays unchanged in the **BUILT** gear.

---

## Step 0: Role Card v4 (Frozen Before Profiles)

Keeps all `v3` fields (target system, span units, must-have lane, excluded lanes, mechanism vocabulary, decay class) and adds three deterministic fields:

| New Field | What to Write | Rule |
| --- | --- | --- |
| **System Mode** | `BUILT` or `OPERATED` | Read the brief's target-shape sentence: *operator* or own / run / execute / manage / handle -> `OPERATED`; *builder* or build / stand up / launch / scale / from scratch -> `BUILT`. First match wins; if absent, majority verb count in responsibilities decides; tie -> `BUILT`. |
| **Substrate** | Employer shape requested by the brief | Derived only from the brief's words (e.g., startup / lean / small team / scale-up -> `<=1,000` employees). If unstated, `UNSET` (any rule requiring Substrate cannot fire). |
| **Lane titles** | Title nouns naming the must-have lane | 2-6 nouns from the brief's own words. Used only by **Lane Ladder**. |

---

## Step 1: Residue Tagging

Keeps all `v3` tags (`CLASS`, `ORIGIN`, `SPAN`, `DOMAIN`, `AGE`, `SEAT`) and adds:

| Tag | Values | Rule |
| --- | --- | --- |
| **VERB** | `BUILD` / `OWNER` / `HELPER` | `BUILD` = built, created, launched, founded, stood up, established, designed and implemented, from scratch. `OWNER` = owned, ran, led, managed, oversaw, directed, headed, responsible for, end-to-end management of. `HELPER` = coordinated, supported, assisted, helped, contributed, co-owned, co-led, partnered, participated (`HELPER` items are always `COMPONENT`). |

**Scale Anchor** (used by **Operator Route**): a counted quantity of the operated system on the same item (shows/cycles per period, `>=2` named shows or sites, attendees, budget owned, team size directed, volume shipped, node count). Vague adjectives ("large", "high-volume") and company revenue never count.

---

## Decision Tree (Two Gears)

```text
Step 0   Role Card v4 (brief only; frozen) -> System Mode = BUILT or OPERATED
Step 1   Extract residue items from WORK seats; tag CLASS, ORIGIN, SPAN, DOMAIN, AGE, SEAT, VERB
Step 2   TOP PICK if ANY route below passes (unless a live tripwire fires -> DIG):
  2-B  BUILDER ROUTE (both gears; unchanged from v3)
         a. FULL triple: SYSTEM + 0-to-1 + SPAN >= 3, non-EXCLUDED, AGE LIVE
            (or DORMANT under the Repeat Builder clause)
         b. >= 2 residue items total
         c. MUST-HAVE GATE (personally owned PARTIAL+ in must-have lane, LIVE or DORMANT)
         If (a) holds but (c) fails -> DIG + MUST-HAVE PROBE
  2-O  OPERATOR ROUTE (OPERATED gear only)
         a. OPERATED TRIPLE: SYSTEM-class + VERB in {OWNER, BUILD} + SPAN >= 4
            + in MUST-HAVE lane + AGE LIVE + SEAT WORK + not EXCLUDED
         b. SCALE ANCHOR on that same item (replaces Proof delta)
         c. >= 2 residue items total
         -> TOP PICK + SCALE PROBE
Step 3   DIG if any hold:
         - PARTIAL-or-better, non-EXCLUDED item with AGE LIVE
         - DORMANT BUILDER PATH: FULL SYSTEM 0-to-1 item, AGE DORMANT -> DIG + CURRENT-SEAT CHECK
         - DORMANT LANE PATH (new, both gears): personally owned (OWNER/BUILD) PARTIAL+ item in
           MUST-HAVE lane, AGE DORMANT (61-120m), SEAT WORK, not EXCLUDED -> DIG + CURRENT-SEAT CHECK
Step 4   Zero-Residue Floor:
         - BUILT gear: STRICT W3 AND (W1 or W2) -> DIG (Low)
         - OPERATED gear: LANE LADDER -> DIG (Low) + THIN-PROFILE PROBE
         Otherwise -> PASS (unless truncation guard blocks)
```

---

## Three New Rules in v4

1. **Operator Route (`2-O`, `OPERATED` gear only):** Drops the 0-to-1 verb and A/B Proof delta requirements and replaces them with three harder-to-fake operator gates: must-have lane match, `SPAN >= 4`, and a counted **Scale Anchor** on the same item. `HELPER` verbs never qualify.
2. **Lane Ladder (Step 4, `OPERATED` gear only):** Non-technical Zero-Residue Floor rescuing thin profiles to `DIG (Low)` (never `TOP PICK`) only when ALL four hold: (1) LIVE `WORK` seat titled with a Role Card lane noun, (2) employer matches `Substrate`, (3) `W1` internal promotion into or within the lane at that employer, (4) not in an excluded lane.
3. **Dormant Lane Path (Step 3, both gears):** Personally owned (`OWNER` or `BUILD`) `PARTIAL+` item in the must-have lane aged 61-120 months reaches `DIG + CURRENT-SEAT CHECK` (never `TOP PICK`).

---

## Cold Holdout Validation (Pack #4: 5 Unseen Field Marketing + 5 Unseen Head of Logistics)

- **Exact Bucket Match:** `7/10` (`70.0%`; `80%` on Field Marketing, `60%` on Logistics)
- **Drop Rejection:** `4/4` (`100.0%`, now `8/8` across Packs #3 and #4)
- **TOP PICK Precision:** `1/1` (`100.0%`; **Operator Route** broke the `0%` cold TOP PICK wall on its first unseen holdout)
- **Full-Text Recall:** `4/4` (`100.0%`); thin-profile misses (`C02`, `C06`) and cross-bullet `BUILT`-gear fragmentation (`C09`) were all 3 exact misses predicted by Foundry before grading.
