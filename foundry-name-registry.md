# Foundry Name Registry

This is the single list of everything Foundry has built, with one memorable name each. Every ship or update in Sourcing Lab opens with the name and version, for example: **Shipped: LOCARD v3 "Wide Net"**.

Last updated: 2026-12-11 (Sprint #5 shipped)

## How names work
- **Evaluation frameworks** are written as `NAME vN "codename"`. The name stays fixed; each version gets a new codename.
- **Discovery plays** keep one name for life. A changed version is a mutation, written `PLAY · M1 "codename"`, then M2, and so on.
- **Gates and rules** get a plain name that says what they check.
- **Tools** get a codename. The file name never changes, so commands that already work keep working.
- **Status** is one of these: LIVE (in use) · TESTING (live test running) · RESERVED (named, not built yet) · ARCHIVED (works, but only for another lane) · KILLED (failed its kill rule).

## 1. Evaluation frameworks (reading a profile)

| Name | What it does | Status |
|---|---|---|
| **LOCARD** | Residue test. Did the person leave proof that they built a system? It checks for a full triple: SYSTEM-class, 0-to-1 and SPAN ≥3. | Family name |
| **WITNESS CHAIN** | Corroboration for thin profiles. Uses W1 craft, W2 artifact and W3 substrate (W3 must be STRICT). | Family name |
| LOCARD v1 + WITNESS CHAIN v1 **"First Light"** | Sprint #1 originals. Pack #1: recall 8/8, TOP precision 3/3. | Superseded |
| LOCARD v2 + WITNESS CHAIN v2 **"Sealed Leak"** | Sprint #2. A single decision tree that sealed the C04 zero-artifact leak. Pack #2 (cold): 5/10 exact buckets. | Superseded |
| LOCARD v3 + WITNESS CHAIN v3 **"Wide Net"** | Sprint #4. Adds a Role Card step plus six named rules for the Pack #2 misses. Frozen before Pack #3 (hash `cffa833a…`). Pack #3 cold: 6/10 exact (drop rejection 4/4, Strong in TOP 0/3). | Superseded |
| LOCARD v4 + WITNESS CHAIN v4 **"Two Gears"** | Sprint #5. Adds System Mode (BUILT or OPERATED gear), the Operator Route, the Lane Ladder and the Dormant Lane Path. Frozen before Pack #4 (hash `cf66cb59…`). Pack #4 cold: 1 TOP / 3 DIG / 6 PASS, bet 7/10, awaiting grade. | LIVE |

### Named rules inside the frameworks
| Rule | What it checks | Since |
|---|---|---|
| **Zero-Residue Floor** | A profile with no residue reaches DIG only if its gear's floor holds: BUILT gear = STRICT W3 plus W1 or W2; OPERATED gear = the Lane Ladder. | v2, split by gear in v4 |
| **Anchor Rule** | The About section can describe parts of a build that Experience already claims, but cannot be the first place a claim appears. | v2 |
| **Parts-as-Mechanism** (was Governance Parts Rule) | ≥3 parts from the Role Card's mechanism vocabulary + a scale anchor + a 0-to-1 verb count as mechanism. | v2, generalized in v3 |
| **Age Window** | LIVE ≤60 months · DORMANT 61-120 · EXPIRED >120. | v2, tiered in v3 |
| **Tripwires** | Cap a profile at DIG for: role overlap ≥6 months (aged, see below), a current role under 3 months, or company revenue credited to the person. | v2 |
| **Flags Never Move Buckets** | Level, comp and logistics issues add a flag and never demote a profile. | v2 |
| **Role Card** | Step 0, from the brief only and frozen before profiles: target system, span units, must-have, excluded lanes, mechanism vocabulary, decay class. | v3 |
| **Dormant Builder Path** | A FULL SYSTEM 0-to-1 build 61-120 months old gives DIG + CURRENT-SEAT CHECK (fixes C05). | v3 |
| **Repeat Builder clause** | A dormant build can reach TOP only in a SLOW lane, with the same system built at ≥2 employers and the Must-Have Gate passing. Most at risk of overfitting. | v3 |
| **Network Span** | SPAN is counted in Role Card units: functions (PM), external nodes (logistics), shows, regions, channels and onsite workstreams (field marketing). | v3 |
| **Must-Have Gate** | TOP needs ≥1 personally owned PARTIAL+ item in the brief's #1 must-have lane (fixes C06). | v3 |
| **Aged Tripwire** | A job overlap counts only if it ended ≤60 months ago (fixes C08). | v3 |
| **Intern = Craft** | Intern, RA, co-op and fellow seats feed W2 craft only, never build residue (fixes C02). | v3 |
| **Savings Origin Test** | A $ or % delta is Proof only for something the person stood up; renegotiation stays INHERITED (fixes C03). | v3 |
| **Same-Bullet Mechanism** | A named change in flow, process or tool counts as mechanism even inside the object's bullet (fixes C03). | v3 |
| **Operator Route** | OPERATED-gear TOP path: one in-lane SYSTEM item with an owner or build verb, SPAN ≥4, LIVE, WORK seat, plus a Scale Anchor on the same item and ≥2 items. No 0-to-1 or Proof needed. Adds SCALE PROBE (fixes C08, C03). | v4 (LIVE) |
| **System Mode** | Role Card field read from the brief's target-shape sentence: operator / run verbs → OPERATED, builder / build verbs → BUILT; first one wins; tie → BUILT. Picks the gear. | v4 |
| **Lane Ladder** | The non-technical Zero-Residue Floor (OPERATED gear only): a LIVE seat titled with a lane noun, at a Substrate-sized employer, reached by promotion at that employer, not excluded → DIG (Low) + THIN-PROFILE PROBE. Never TOP (fixes C09). | v4 |
| **Dormant Lane Path** | A personally owned PARTIAL+ must-have-lane item 61-120 months old → DIG + CURRENT-SEAT CHECK, both gears (fixes C05). | v4 |
| **Scale Anchor** | A counted quantity of the operated system on the same item (shows per year, attendees, budget, team size, volume, nodes). Replaces Proof on the Operator Route. | v4 |
| **VERB tag** | Every item is tagged BUILD, OWNER or HELPER. HELPER items are always COMPONENT. | v4 |
| **Substrate** | Role Card field for the employer shape the brief asks for (startup or lean → ≤1,000 employees). UNSET if the brief says nothing. | v4 |

## 2. Discovery plays (finding people)

| Play | Idea | Status |
|---|---|---|
| **Integration Wake** | Find people through vendor and consortium exhaust: integration stories, ops talks, lab-automation repos. | ARCHIVED for lab-automation builders |
| **Credit Line** | Find people through the "Project administration" contributor role on research papers. | KILLED for PM/Ops (0/5) · ARCHIVED for Scientist / Comp Bio (2/5) |
| **Champion Ledger** | Find people through named, titled quotes in vendor customer stories. | **KILLED at $0** (Smartsheet PM 0/5). Vendor-story plays retired in Sprint #5 |
| Champion Ledger · M1 **"Freight Lane"** | The single allowed mutation: logistics vendor stories, 30-month freshness, Two-Key Check v2. | **KILLED at $0** (0/5 Two-Key Check v2) |
| **Docket Trail** | Find logistics leaders through signed public comments on federal regulatory dockets. | **KILLED at the gate** (Sprint #5): the public API hides organization and location; 9/20 anonymous |
| **Roll Call** | Find logistics leaders through self-introductions in public federal advisory-committee meeting transcripts. | **GATE FAIL, not built** (Sprint #5): 11/20 in family and dated, only 3/20 with a US city/state on the item |

## 3. Gates and checks (used by every play)

| Name | What it checks | Status |
|---|---|---|
| **Population Gate** | Hand-check about 20 source items. Run the play only if ≥8/20 (40%) are in the target role family AND carry a US city/state AND a real native date (all three keys since Sprint #5). | LIVE (v2) |
| **Two-Key Check v2** | Key A = the vendor story (seat, system moved, first-person verb). Key B = one independent public echo (same name + employer + ops seat, ≤12 months). Freshness = story ≤30 months or Key B. No podcasts required. | LIVE (v2, Sprint #4) |
| **Visible-Title Exception** | Proposal: when every item prints its holder's title, a gate share under 40% costs yield, not precision. | WITHDRAWN with Champion Ledger |
| **Five-Prospect Verdict** | The pre-registered Precision@5 kill rule: ≤2/5 kills, ≥3/5 promotes to a 25-prospect run. Strict index order, no cherry-picking. | LIVE |

## 4. Tools (all in `tools/`, Python standard library only, run with `python3 -I`)

| Codename | File | What it does | Status |
|---|---|---|---|
| **Byline Finder** | `credit_search.py` | Finds open-access papers by company affiliation (Europe PMC). | ARCHIVED with Credit Line |
| **Role Reader** | `credit_roles.py` | Pulls each author's contributor roles from paper full text. | ARCHIVED. Swap to NCBI PMC E-utilities on reuse |
| **Signature Sieve** | `signature_filter.py` | Keeps Project-administration authors who have a build role and are not a PI. | ARCHIVED |
| **Bridge Check** | `bridge_check.py` | Checks persistence and cross-field reach for one ORCID (OpenAlex + ORCID). | ARCHIVED |
| **Quote Harvester M1** | `champion_ledger.py` | Sitemap or index input (newest first), page dates, a 30-month fresh window, a stamped-date detector, lane TARGET tagging, an automatic Population Gate share, inline quotes. Names hidden by default. | ARCHIVED with Champion Ledger |
