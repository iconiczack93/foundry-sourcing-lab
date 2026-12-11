# Foundry Name Registry

This is the single list of everything Foundry has built, with one memorable name each. Every ship or update in Sourcing Lab opens with the name and version, for example: **Shipped: LOCARD v3 "Wide Net"**.

Last updated: 2026-12-11 (Sprint #4 shipped)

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
| LOCARD v3 + WITNESS CHAIN v3 **"Wide Net"** | Sprint #4. Adds a Role Card step plus six named rules for the Pack #2 misses. Frozen before Pack #3 (hash `cffa833a…`). Pack #3 cold: 0 TOP / 4 DIG / 6 PASS, awaiting grade. | LIVE |

### Named rules inside the frameworks
| Rule | What it checks | Since |
|---|---|---|
| **Zero-Residue Floor** | A profile with no residue reaches DIG only if STRICT W3 holds, plus W1 or W2. | v2 |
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
| **Operator Route** | Possible v4 TOP path for operated (not built) systems. Pre-registered in Sprint #4 §2.6; applies only if Pack #3 grading shows the pattern. | RESERVED for v4 |

## 2. Discovery plays (finding people)

| Play | Idea | Status |
|---|---|---|
| **Integration Wake** | Find people through vendor and consortium exhaust: integration stories, ops talks, lab-automation repos. | ARCHIVED for lab-automation builders |
| **Credit Line** | Find people through the "Project administration" contributor role on research papers. | KILLED for PM/Ops (0/5) · ARCHIVED for Scientist / Comp Bio (2/5) |
| **Champion Ledger** | Find people through named, titled quotes in vendor customer stories. | TESTING. PM lane: Smartsheet passes the gate (9/20); Airtable and Notion fail |
| Champion Ledger · M1 **"Freight Lane"** | The single allowed mutation: logistics vendor stories, 30-month freshness, Two-Key Check v2. | SHIPPED. Gate FAIL on all logistics sources (best: ShipBob 35%). Waiting on Helm: strict kill, or Visible-Title Exception and a 5-prospect test |

## 3. Gates and checks (used by every play)

| Name | What it checks | Status |
|---|---|---|
| **Population Gate** | Hand-check about 20 source items. Run the play only if ≥8/20 (40%) come from the target role family. Sprint #3 used 25%; Helm's Sprint #4 brief set 40%. | LIVE |
| **Two-Key Check v2** | Key A = the vendor story (seat, system moved, first-person verb). Key B = one independent public echo (same name + employer + ops seat, ≤12 months). Freshness = story ≤30 months or Key B. No podcasts required. | LIVE (v2, Sprint #4) |
| **Visible-Title Exception** | Proposal: when every item prints its holder's title, a gate share under 40% costs yield, not precision. | PROPOSED: needs a Helm or Zack yes |
| **Five-Prospect Verdict** | The pre-registered Precision@5 kill rule: ≤2/5 kills, ≥3/5 promotes to a 25-prospect run. Strict index order, no cherry-picking. | LIVE |

## 4. Tools (all in `tools/`, Python standard library only, run with `python3 -I`)

| Codename | File | What it does | Status |
|---|---|---|---|
| **Byline Finder** | `credit_search.py` | Finds open-access papers by company affiliation (Europe PMC). | ARCHIVED with Credit Line |
| **Role Reader** | `credit_roles.py` | Pulls each author's contributor roles from paper full text. | ARCHIVED. Swap to NCBI PMC E-utilities on reuse |
| **Signature Sieve** | `signature_filter.py` | Keeps Project-administration authors who have a build role and are not a PI. | ARCHIVED |
| **Bridge Check** | `bridge_check.py` | Checks persistence and cross-field reach for one ORCID (OpenAlex + ORCID). | ARCHIVED |
| **Quote Harvester M1** | `champion_ledger.py` | Sitemap or index input (newest first), page dates, a 30-month fresh window, a stamped-date detector, lane TARGET tagging, an automatic Population Gate share, inline quotes. Names hidden by default. | LIVE (M1) |
