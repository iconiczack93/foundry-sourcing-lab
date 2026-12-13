# Zero-Dollar Discovery Plays & Gates

Every discovery play in Foundry Sourcing Lab runs at `$0.00` against public pages or keyless public APIs, hides prospect names by default, and faces pre-registered kill criteria.

---

## Standard Gates (Applied to Every Play)

1. **Population Gate (`>=40%`):** Before running any precision test, check 20 source items from the target channel. Continue only if at least `8/20` (`40%`) belong to the target role family. Invented after `Credit Line` validated its script cleanly while pulling `0/5` PMs because the underlying population was scientists.
2. **Two-Key Check v2:**
   - **Key A (Primary artifact):** Vendor story shows a `LEAD` or `OPERATOR` seat in-lane, a concrete system moved, and a first-person action verb.
   - **Key B (Independent public echo):** Same name + same employer + in-lane seat dated `<=12` months on any non-vendor public source (team page, press release, trade press, conference/award page, job posting, or view-only public profile). No podcast appearance required.
   - **Freshness:** Reliable story date `<=30` months, or Key B confirms the current seat.
3. **Five-Prospect Verdict:** Run strictly on the first 5 passing prospects in deterministic index order (zero cherry-picking). `<=2/5` verified = **KILL**; `>=3/5` verified = **PROMOTE** to a 25-prospect run.

---

## Discovery Plays

### 1. Credit Line (`KILLED` for PM/Ops · `ARCHIVED` for Scientist / Comp Bio)
- **Hypothesis:** Find hands-on technical builders by mining the CRediT `"Project administration"` contributor role combined with technical build roles (`Software`, `Methodology`, `Data curation`, `Validation`, `Resources`, `Investigation`) while excluding PI roles (`Supervision`, `Funding acquisition`).
- **Live `$0` Test Result:** Parsed 77 full papers across 25 biotech companies in 6 seconds via NCBI PMC XML.
  - **PM/Ops precision:** `0/5` (`0%`) -> **KILLED**. On scientific papers, `"Project administration"` is held by lead research scientists and medical publication writers, not operating PMs.
  - **Scientist bonus signal:** `2/5` (`40%`) genuine computational/synthetic biologists -> **ARCHIVED** for Scientist roles (using NCBI E-utilities batch XML instead of Europe PMC single-paper fetches).

### 2. Integration Wake (`ARCHIVED` for Lab-Automation Builders)
- **Hypothesis:** Find builders through public integration case studies, ops conference talks, and public lab-automation repositories.
- **Status:** Archived for technical lab-automation hiring; talk/repo arms skew toward engineers and scientists rather than non-publishing PM/Ops leaders.

### 3. Champion Ledger (`KILLED` at `$0`)
- **Hypothesis:** Operations and logistics software customer stories quote the exact customer-side operator who ran the rollout, along with the system changed and before/after metrics.
- **Sprint #3 Live `$0` Micro-Test (ShipBob):**
  - Target ops/logistics population: **5/5 (`100%`)**
  - Strict v1 2-source verification: **2/5 (`40%`)** -> triggered **MUTATE ONCE** (missed on stale `>36m` stories and quiet mid-level builders who never appeared on podcasts).

### 4. Champion Ledger · M1 "Freight Lane" + Smartsheet PM (`KILLED` in Sprint #4)
- **Single Allowed Mutation:** Upgraded `champion_ledger.py` (**Quote Harvester M1**) with newest-first sitemap parsing, page-date extraction (`--fresh-months 30`), a re-stamped date detector, automated `--lane logistics|pm` Population Gate scoring, and **Two-Key Check v2**.
- **Sprint #4 Live `$0` Five-Prospect Verdicts:**
  - **Logistics (`Freight Lane`, Flexport + ShipBob):** `5/5` (`100%`) target family, **0/5 (`0%`) strict `Two-Key Check v2`** -> **KILLED.** Two structural blockers: mid-market ops leaders rarely have non-LinkedIn public press/team pages (`$0` Key B wall), and Flexport + ShipBob skewed **80% non-US (`4/5`)** for a US search.
  - **Senior PM (`Smartsheet`):** `5/5` (`100%`) target family, **0/5 (`0%`) strict `Two-Key Check v2`** -> **KILLED.** All `20/20` stories are undated and hit the same `$0` Key B wall.
- **Live `$0` Population Gate Results (2026-12-11):**

| Vendor | Lane | Target Share | Gate (`>=40%`) | Notes |
| --- | --- | --- | --- | --- |
| **Smartsheet** | PM | **9/20 (45%)** | **PASS** | Pages undated (`20/20`), so Key B proves freshness |
| ShipBob | Logistics | 7/20 (35%) | FAIL (strict) | Real dates; strong operator titles printed visibly |
| Flexport | Logistics | 3/9 (33%) | FAIL (strict) | Real dates; closest cross-border B2B match |
| EasyPost | Logistics | 2/20 (10%) | FAIL | Dates re-stamped; mostly quotes founders/CEOs |
| Shippo | Logistics | 2/20 (10%) | FAIL | Dates re-stamped; mostly quotes founders/CEOs |
| Notion | PM | 1/12 (8%) | FAIL | Only 12 stories indexed; skews product/eng |
| Airtable | PM | 0/20 (0%) | FAIL | Skews creative ops / post-production |
| project44 / Zonos | Logistics | n/a | FAIL | JS-rendered or no story index at `$0` |

### 5. Docket Trail & Roll Call (`KILLED AT GATE` in Sprint #5, Zero Wasted Code)
- **Upgraded 3-Key Population Gate (`>=8/20`):** Every candidate item must natively carry (1) target role family, (2) explicit US city/state, and (3) a real native date before any scraper or 5-prospect test is built.
- **Sprint #5 Live Gate Audit (`$0.00`):**
  - **Docket Trail** (federal regulatory comment dockets): `0/20` US city/state (`9/20` anonymous; API strips org/location) -> **KILLED AT GATE.**
  - **Roll Call** (federal shipper-advisory meeting transcripts): `11/20` (`55%`) in-lane and dated, but only `3/20` (`15%`) stated a US city/state -> **GATE FAIL (NOT BUILT).**
  - **State freight advisory rosters:** dominated by public agencies, associations, and carriers -> **KILLED AT GATE.**
- **Lesson for Sprint #6:** Federal/state regulatory sources split titles from cities. Next `$0` sweep targets native single-item public sources carrying Name + Title/Role + US City/State + Date together.

### 6. Single-Item Public Sweep (`Luma Hosts`, `Eventbrite Organizers`, `Moves Column`, `Speaker Roster` — `KILLED AT GATE` in Sprint #6)
- **Live 3-Key Population Gate Results (`$0.00`, zero wasted code):**
  - **Luma Hosts:** City + Date `20/20`, in-family host title `1/20` -> **GATE FAIL.**
  - **Eventbrite Organizers:** City + Date `20/20`, titled person `0/20` -> **GATE FAIL.**
  - **Moves Column (business journals & trade-press roundups):** Business journals bot-walled (`HTTP 403`); trade-press roundups `<=4/20` US location with stale dates (`2008`/`2019`) -> **GATE FAIL / BLOCKED.**
  - **Speaker Roster (freight/delivery conference pages):** In-family title `6/20`, US location `0/20`, per-item date `0/20` -> **GATE FAIL.**
- **Empirical Pattern (9 consecutive `$0` sources):** Event platforms carry City + Date without Job Title; people directories carry Name + Title without US City + Per-Item Date.
- **Next Candidate (`Dateline Wire`, `RESERVED` for Sprint #7):** Personnel-announcement press releases natively carrying `CITY, State, Date` + Name + New Title on one public item (`HTTP 200`, `6/20` US datelines pre-filter). If `Dateline Wire` also fails `<8/20` (or fails on title-level / company-size skew), that establishes `10/10` empirical proof to pivot `$0` discovery R&D to two-hop public joins or technical/research builder artifacts.

### 7. Dateline Wire (`KILLED AT GATE` in Sprint #7 — `10/10` Non-Tech Ceiling Certified)
- **Live 3-Key Population Gate Results (`$0.00`, zero tool code shipped):** Screened `798` PR Newswire personnel releases (`23` role-family matches; strict `n=20` audit): Native Date `20/20 (100%)`, Named Person `18/20 (90%)`, US Dateline `15/20 (75%)`, Strict Target Role Family **`1/20 (5%)`** (`4/20` loose) due to **`72%` Board/C-suite/EVP skew** (~0.4 usable prospects/week nationwide) -> **KILLED AT GATE.**
- **Decisive Pivot (Sprint #8):** Formally retires `$0` single-item public discovery for mid-level US non-engineering roles after **10/10 empirical failures** (`Credit Line` PM/Ops, `Champion Ledger`, `Freight Lane`, `Docket Trail`, `Roll Call`, `Luma Hosts`, `Eventbrite Organizers`, `Moves Column`, `Speaker Roster`, `Dateline Wire`). Pivots Sprint #8 `$0` discovery to **Option B: native public artifacts for technical, lab-automation, and scientific builders** (USPTO granted patents, NCBI PMC, GitHub/PyPI), where real builders leave dated, attributable public work artifacts.

### 8. Bench Commit & Methods Byline (`KILLED AT GATE` in Sprint #8, Zero Wasted Code)
- **Live 3-Key Population Gate Results (`$0.00`, technical lab-automation builders):**
  - **Bench Commit** (public Python lab-automation GitHub repos: Opentrons, PyLabRobot, SiLA 2, liquid handling): Name `14/20`, Role `17/20`, Date `14/20`, US city/state `5/20` (profile location blank `11/20`, non-US `4/20`); all four keys together **`1/20 (5%)`** -> **GATE FAIL (NOT BUILT).**
  - **Methods Byline** (first authors of open-access NCBI PMC lab-automation software/methods papers with linked Python repo): Name `20/20`, Date `20/20`, US `3/20`, Role `1/20`; all four keys together **`0/20 (0%)`** -> **GATE FAIL (NOT BUILT).**
- **Next Proposed `$0` Technical Source:** Granted US patents (USPTO / PatentsView) in lab-automation analyzer classes, where inventor city/state and grant date are required fields on the same public record.
