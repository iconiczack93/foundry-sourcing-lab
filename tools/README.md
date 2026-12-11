# Zero-Dollar Sourcing Tools

All tools use Python 3 standard library only (zero third-party dependencies, zero API keys) and run cleanly with `python3 -I`.

| Codename | Script | Play | Status | What It Does |
| --- | --- | --- | --- | --- |
| **Quote Harvester M1** | `champion_ledger.py` | Champion Ledger / Freight Lane | LIVE | Reads vendor sitemaps or case-study index pages newest-first, extracts story publish dates, detects re-stamped dates, tags quote attributions (`EXEC` / `LEAD` / `OPERATOR` / `OTHER` + `*TARGET`), computes Population Gate pass/fail, and hides names by default (`--show-names` to reveal) |
| **Byline Finder** | `credit_search.py` | Credit Line | ARCHIVED | Queries Europe PMC for open-access full-text papers by affiliation |
| **Role Reader** | `credit_roles.py` | Credit Line | ARCHIVED | Extracts structured JATS/CRediT contributor roles and author contribution statements from full-text XML |
| **Signature Sieve** | `signature_filter.py` | Credit Line | ARCHIVED | Filters for `Project administration` + technical build role while excluding PI roles (`Supervision`, `Funding acquisition`) |
| **Bridge Check** | `bridge_check.py` | Credit Line | ARCHIVED | Checks publication persistence (`>=2` works `>=12m` apart), research-field spread, and public employments via keyless OpenAlex + ORCID APIs |

## Quick Examples

```bash
# Run Population Gate on Smartsheet customer stories (names hidden by default)
python3 -I tools/champion_ledger.py https://www.smartsheet.com/sitemap.xml '^/customers/[a-z0-9-]+/?$' --lane pm --fresh-months 0

# Run Freight Lane logistics gate on Flexport customer stories
python3 -I tools/champion_ledger.py https://www.flexport.com/customers/ '^/customers/(?!category)[a-z0-9-]+/$' --lane logistics
```
