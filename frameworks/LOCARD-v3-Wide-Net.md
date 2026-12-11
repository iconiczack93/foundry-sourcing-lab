# LOCARD v3 + WITNESS CHAIN v3 "Wide Net"

> Clean-room evidence evaluation framework designed by Foundry in Sprint #4. Frozen and SHA-256 hashed (`cffa833a...`) before opening Blind Challenge Pack #3 (Field Marketing).

## Core Principle

Every role-specific choice (span units, must-have lane, mechanism vocabulary, decay speed) lives in a **Role Card** written from the role brief alone before a single candidate profile is opened. The reading rules and decision tree stay role-neutral.

---

## Step 0: Role Card (Frozen Before Profiles)

| Field | What to write | Rule |
| --- | --- | --- |
| **Target system** | What this hire builds or runs | One sentence in the brief's own words |
| **Span units** | What one unit of SPAN counts | Program roles: distinct functions served. Physical networks: external nodes (carriers, countries, sites, customs regimes, 3PLs). Field / event / GTM roles: distinct shows or series, regions/territories, channels/partners, onsite workstreams. |
| **Must-have lane** | The brief's #1 non-negotiable | Only what the brief explicitly requires (skip and log if none) |
| **Excluded lanes** | Anti-pattern lanes ruled out by the brief | Only lanes the brief explicitly excludes |
| **Mechanism vocabulary** | Concrete parts of the target system | 6-12 nouns a domain interviewer could probe in 10 minutes |
| **Decay class** | `SLOW` or `FAST` | `SLOW`: physical networks, manufacturing, regulated/quality systems. `FAST`: software, GTM, marketing, events, project tooling. |

The Role Card is written once, frozen, and never edited after reading the first profile.

---

## Step 1: Residue Tagging

A **residue item** is a claim inside Experience text containing an **Object** (something that did not exist before) plus a **Mechanism** (a concrete detail a domain interviewer could falsify in 10 minutes). With a **Proof**, the item is `FULL`; without one, it is `PARTIAL`.

| Tag | Values | Notes |
| --- | --- | --- |
| `CLASS` | `SYSTEM` / `COMPONENT` | `SYSTEM` means single owner of a full workflow, system, or first-ever milestone |
| `ORIGIN` | `0-to-1` / `INHERITED` | Evaluated via build verbs and the Savings Origin Test |
| `SPAN` | Count of Role Card span units | Role-specific via Step 0 |
| `DOMAIN` | `TARGET` / `NEUTRAL` / `EXCLUDED` | Judged by workflow, never by topic buzzwords |
| `AGE` | Months since role ended | `LIVE` (<=60m) · `DORMANT` (61-120m) · `EXPIRED` (>120m) |
| `SEAT` | `WORK` / `CRAFT` | `CRAFT` = intern, co-op, research assistant, fellow, apprentice, trainee, student, volunteer |

**Valid Proof:** a measurable delta the person controlled, an external milestone, or a first-ever process at that employer. Company-level revenue, headcount coordinated, and vague phrases ("improved productivity") never count.

---

## Five Named Reading Rules

1. **Anchor Rule:** The summary/About section may elaborate parts of a build that Experience already claims (same object, same employer), but never originates a claim on its own.
2. **Parts-as-Mechanism:** `>=3` named parts from the Role Card's mechanism vocabulary + a scale anchor + a 0-to-1 verb count as Mechanism and attach a `MECHANISM PROBE` flag.
3. **Same-Bullet Mechanism:** A mechanism sitting in the same bullet or sentence as the object counts when it names a concrete structural change (flow, route, process, tool, SOP, format). Bare verbs ("improved", "optimized") do not count.
4. **Savings Origin Test:** A `$` or `%` delta counts as Proof only for something the person stood up (new node, lane, program, process, event, channel, tool). Rate or vendor renegotiation on an existing setup is `INHERITED` and cannot create a residue item alone.
5. **Intern = Craft:** `CRAFT`-seat output feeds Witness `W2` only and never counts as build residue at Steps 2-3.

---

## Decision Tree

```text
Step 0  Role Card (written from brief only; frozen before profiles)
Step 1  Extract residue items from WORK seats and tag them
Step 2  TOP PICK if ALL hold:
          a. FULL triple: SYSTEM + 0-to-1 + SPAN >= 3 (Role Card units), non-EXCLUDED,
             AGE LIVE (or DORMANT under the Repeat Builder clause)
          b. >= 2 residue items total
          c. MUST-HAVE GATE: >= 1 PARTIAL-or-better item in the must-have lane,
             personally owned (0-to-1 or owner verb), AGE LIVE or DORMANT
        -> TOP PICK, unless a live tripwire fires -> DIG
        If (a) holds but (c) fails -> DIG + MUST-HAVE PROBE
Step 3  DIG if any hold:
          - PARTIAL-or-better, non-EXCLUDED item with AGE LIVE
          - DORMANT BUILDER PATH: FULL SYSTEM 0-to-1 item with AGE DORMANT
            -> DIG + CURRENT-SEAT CHECK
Step 4  Zero-Residue Floor (WITNESS CHAIN v3):
          STRICT W3 AND (W1 or W2) -> DIG (Low)
          Otherwise -> PASS (unless truncation guard blocks)
```

### Repeat Builder Clause (TOP Route for Dormant Builders)
A `DORMANT` (61-120m) FULL triple satisfies Step 2a only when all three hold:
1. Role Card decay class is `SLOW`.
2. The person built the same kind of system 0-to-1 at `>=2` different employers.
3. The Must-Have Gate passes.

Always attaches `CURRENT-SEAT CHECK`. In a `FAST` lane, dormant builders cap at `DIG`.

---

## WITNESS CHAIN v3 (Step 4 Only)

Corroboration floor for thin/under-written profiles (can reach `DIG` Low, never `TOP PICK`):
- **W1 (Endorsement):** internal promotion or rehire.
- **W2 (Craft origin):** hands-on craft origin, including `CRAFT`-seat output and older (`>60m`) craft residue.
- **STRICT W3 (Substrate):** build-the-machine employer + technical role scope + mid-build tenure.

---

## Tripwires and Flags

**Tripwires** (cap a profile at `DIG`):
- **Aged Tripwire:** two full-time roles at different employers overlapping `>=6` months, counted only if the overlap ended `<=60` months ago.
- Most recent role `<3` months.
- Company revenue credited to an individual.

**Flags** (inform the screen; never move a bucket):
- `COMP/LEVEL CHECK`
- `CURRENT-SEAT CHECK`
- `MECHANISM PROBE`
- `MUST-HAVE PROBE`
- `NUMBER MISMATCH`
- `SAME-EMPLOYER CROSS-CLAIM`
- `TRUNCATED`
