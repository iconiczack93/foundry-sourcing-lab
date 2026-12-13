# Zero-Dollar Sourcing Tools

All tools use Python 3 standard library only (zero third-party dependencies, zero API keys) and run cleanly with `python3 -I`.

| Codename | Script | Play | Status | What It Does |
| --- | --- | --- | --- | --- |
| **Carbon Copy v1** | `carbon_copy.py` | Split Ticket / Blind Eval | FROZEN | Applies a frozen route-to-forecast transformation to sealed readings without reading outcomes; enforces SHA-256 input verification, duplicate-key rejection, and non-overwrite writes |
| **Counterproof v1** | `counterproof.py` | Twin Read / Blind Eval | FROZEN | Standalone exact-fraction (`fractions.Fraction`) gate calculator for paired dual-reader benchmarks; separates arithmetic verdicts from conservative integrity holds |
| **Quote Harvester M1** | `champion_ledger.py` | Champion Ledger / Freight Lane | ARCHIVED | Reads vendor sitemaps or case-study index pages newest-first, extracts story publish dates, detects re-stamped dates, tags quote attributions (`EXEC` / `LEAD` / `OPERATOR` / `OTHER` + `*TARGET`), computes Population Gate pass/fail, and hides names by default (`--show-names` to reveal) |
| **Byline Finder** | `credit_search.py` | Credit Line | ARCHIVED | Queries Europe PMC for open-access full-text papers by affiliation |
| **Role Reader** | `credit_roles.py` | Credit Line | ARCHIVED | Extracts structured JATS/CRediT contributor roles and author contribution statements from full-text XML |
| **Signature Sieve** | `signature_filter.py` | Credit Line | ARCHIVED | Filters for `Project administration` + technical build role while excluding PI roles (`Supervision`, `Funding acquisition`) |
| **Bridge Check** | `bridge_check.py` | Credit Line | ARCHIVED | Checks publication persistence (`>=2` works `>=12m` apart), research-field spread, and public employments via keyless OpenAlex + ORCID APIs |

## Quick Examples

```bash
# Verify Carbon Copy v1 against all six routes and nine invalid fixtures
python3 -I tools/carbon_copy.py check

# Run Counterproof v1 exact-fraction gate arithmetic on its built-in fictional table
python3 -I tools/counterproof.py

# Run Population Gate on Smartsheet customer stories (names hidden by default)
python3 -I tools/champion_ledger.py https://www.smartsheet.com/sitemap.xml '^/customers/[a-z0-9-]+/?$' --lane pm --fresh-months 0

# Run Freight Lane logistics gate on Flexport customer stories
python3 -I tools/champion_ledger.py https://www.flexport.com/customers/ '^/customers/(?!category)[a-z0-9-]+/$' --lane logistics
```
