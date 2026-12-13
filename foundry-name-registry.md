# Foundry Name Registry

This is the single list of everything Foundry has built, with one memorable name each. Every ship or update in Sourcing Lab opens with the name and version, for example: **Shipped: LOCARD v3 "Wide Net"**.

Updated December 13, 2026 · Offline experiments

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
| LOCARD v4 + WITNESS CHAIN v4 **"Two Gears"** | Sprint #5. Adds System Mode (BUILT or OPERATED gear), the Operator Route, the Lane Ladder and the Dormant Lane Path. Frozen before Pack #4 (hash `cf66cb59…`). Pack #4 graded: **7/10 exact**, drop rejection 4/4 (100%), TOP precision 1/1 (100%), Strong in TOP 1/4. | Superseded |
| LOCARD v5 + WITNESS CHAIN v5 **"Loose Threads"** | Sprint #6. Ties split evidence together along named seams: Seat Stitch, Must-Have Ladder, Tenure Carry, Field Title Gate, Own-Voice Witness, Post Lift. Frozen before Pack #5 (hash `57f14ad0…`). Pack #5 graded: **6/10 exact** (bet 6/10), drop rejection 4/4 (12/12 across Packs #3-#5), recall 5/6 (83.3%), TOP precision 1/2, Strong in TOP 1/4 (BUILT 0/2). | Superseded |
| LOCARD v6 + WITNESS CHAIN v6 **"Load Bearing"** | Sprint #7. Asks which single piece of evidence carries each verdict: Last-Seat Lock, Tri-System Proof, Rung Echo, Named Show Count, plus two Role Card fields. Frozen before Pack #6 (hash `f7ea6413…`, 2026-12-11 14:55 UTC). Training replay: Pack #5 = 9/10, Packs #1-#4 unchanged, 0 drop regressions. Pack #6 cold: see sprint-07 report, awaiting grade. | LIVE |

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
| **Seat Stitch** | BUILT gear: DONE-tense bullets at one employer (promotions allowed) can merge into one item if one is a BUILD anchor on a physical target system, all name the same system family, and a counted Proof passes the Savings Origin Test. Adds STITCH PROBE (fixes Pack #4 C09; keeps duty lists out). | v5 |
| **Must-Have Ladder** | BUILT-gear non-technical Zero-Residue Floor: ≥2 sequential promotions at a Substrate, ≥+10% growth, non-3PL product company, top rung LIVE and titled with a must-have noun (import, export, customs, international, cross-border, trade compliance; never "global"), no excluded rung → DIG (Low). Never TOP (fixes Pack #4 C06). | v5 |
| **Tenure Carry** | The new-role tripwire reads employer tenure: fires if <3 months at the employer, or seat <3 months AND employer <6 months (fixes Pack #4 C02). | v5 |
| **Field Title Gate** | "Field" + "marketing" counts as a lane title only at a Substrate employer, with no excluded qualifier, and with physical-event corroboration. The qualifier list (digital, demand gen, ops, HR, recruiting, internal…) applies to every lane title. | v5 |
| **Own-Voice Witness** | Only "shared this"/"posted this" posts dated inside the lane seat and carrying a counted physical-event fact count as a witness; likes, reposts, comments and hiring posts never do. Never originates an item. | v5 |
| **Post Lift** | OPERATED gear: Lane Ladder + ≥2 Own-Voice posts with counted quantities showing SPAN ≥4 + no tripwire → TOP + SCALE PROBE + THIN-PROFILE PROBE. Pre-registered as the rule most at risk of overfitting. | v5 |
| **Must-have title nouns / Excluded title qualifiers** | Two new Role Card fields that feed the Ladder and the Field Title Gate. | v5 |
| **Last-Seat Lock** | Operator Route only: the qualifying item must sit in employer chapter 1 or 2 (chapter 3+ only if every newer chapter is commercial and in-lane); no ≥12-month non-commercial or out-of-lane pivot after it; nonprofit / fundraising / campus events never qualify. Fails → DIG (fixes Pack #5 C05). | v6 |
| **Tri-System Proof** | BUILT gear, inside Seat Stitch: ≥3 DONE-tense BUILD-verb items at one employer, each a different physical subsystem family, with ≥1 hard SLA or regulated regime (customs, hazmat, DG, cold chain) = Proof substitute. DUTY, HELPER, INHERITED and NEUTRAL software/planning never count. Adds OPS PROOF PROBE (fixes Pack #5 C07). | v6 |
| **Rung Echo** | Must-Have Ladder: a generic lane top title passes the must-have check when LIVE rungs at the same employer name ≥2 must-have mechanism groups, ≥1 of them regulated border (customs, tariff, import/export compliance). Never TOP (fixes Pack #5 C10). | v6 |
| **Named Show Count** | Reading fix: ≥2 distinct named physical shows on one item = Scale Anchor (the v4 clause, applied as written); paragraph seats split into one item per distinct claim sentence (fixes Pack #5 C03). | v6 |
| **Physical subsystem families / Must-have mechanism groups** | Two new Role Card fields that feed Tri-System Proof and Rung Echo. EMPTY for software or process targets, so neither rule can fire there. | v6 |

## 2. Discovery plays (finding people)

| Play | Idea | Status |
|---|---|---|
| **Integration Wake** | Find people through vendor and consortium exhaust: integration stories, ops talks, lab-automation repos. | ARCHIVED for lab-automation builders |
| **Credit Line** | Find people through the "Project administration" contributor role on research papers. | KILLED for PM/Ops (0/5) · ARCHIVED for Scientist / Comp Bio (2/5) |
| **Champion Ledger** | Find people through named, titled quotes in vendor customer stories. | **KILLED at $0** (Smartsheet PM 0/5). Vendor-story plays retired in Sprint #5 |
| Champion Ledger · M1 **"Freight Lane"** | The single allowed mutation: logistics vendor stories, 30-month freshness, Two-Key Check v2. | **KILLED at $0** (0/5 Two-Key Check v2) |
| **Docket Trail** | Find logistics leaders through signed public comments on federal regulatory dockets. | **KILLED at the gate** (Sprint #5): the public API hides organization and location; 9/20 anonymous |
| **Roll Call** | Find logistics leaders through self-introductions in public federal advisory-committee meeting transcripts. | **GATE FAIL, not built** (Sprint #5): 11/20 in family and dated, only 3/20 with a US city/state on the item |
| **Luma Hosts** | Field-marketing people as hosts of public city event calendars. | **GATE FAIL, not built** (Sprint #6): city + date 20/20, in-family host title 1/20 |
| **Eventbrite Organizers** | Field-marketing people as organizers of public trade-show listings. | **GATE FAIL, not built** (Sprint #6): city + date 20/20, titled person 0/20 |
| **Moves Column** | Logistics leaders from business-journal and trade-press people-moves notices. | **GATE FAIL / BLOCKED** (Sprint #6): business journals bot-walled at $0; trade-press roundups ≤4/20 with US location, dates stale (2008/2019) |
| **Speaker Roster** | Logistics leaders from 2026 freight / delivery conference speaker pages. | **GATE FAIL, not built** (Sprint #6): in-family title 6/20, US location 0/20, per-item date 0/20 |
| **Dateline Wire** | Personnel-announcement press releases: native "CITY, State, Date" dateline + name + new title on one item. | **GATE FAIL, not built** (Sprint #7): US dateline 15/20, date 20/20, in-family role 1/20 strict (4/20 loose); 13 of 18 named people board / C-suite / EVP; family filter matched 23 of 798 releases |

**$0 single-item discovery ceiling (Sprint #7): 10/10 failures** for mid-level US non-engineering roles (Credit Line PM/Ops, Champion Ledger, Freight Lane, Docket Trail, Roll Call, Luma Hosts, Eventbrite Organizers, Moves Column, Speaker Roster, Dateline Wire). The only $0 plays that ever scored were technical (Credit Line Scientist 2/5, Integration Wake). Sprint #8 proposal: Option B, native-artifact discovery for technical builders (patents, PMC, GitHub).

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

## 5. Offline experiments and checks

| Name | Source | Question |
|---|---|---|
| Proof Run v1 “Offline Replay” | [Run all checks](experiments/README.md) | Can the published code reproduce the fictional experiments from scratch? |
| Forge v1 “Proof Before Change” | [Forge Review](skills/forge-review/SKILL.md) | Did the new rule lose earlier successes despite a better total? |
| Switchyard v1 “Who Did the Work?” | [Solver](experiments/switchyard/switchyard.py) | Which crew assignments fit the records? |
| Fourth Crew and Loose Slip v1 | [Roster](experiments/switchyard/boundary.py) and [copies](experiments/switchyard/loose_slip.py) | What breaks when a crew is missing or one account appears twice? |
| Switchyard v2 “On Site” | [Decision rule](experiments/on_site/onsite.py) | Which duties actually prevent someone from doing the work? |
| Exact Part and First Bet v1 | [Evidence checks](experiments/second_lives/credit.py) | Do the actor, task and stage match, and did a commitment precede the result? |
| Second Lives v1 “One Missing Line” | [Simulation](experiments/second_lives/world/whole.py) | How often can a reused ticket credit the wrong job? |
