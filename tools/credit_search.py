#!/usr/bin/env python3
"""Credit Line step 1 ($0): find open-access full-text papers by affiliation via the free Europe PMC search API.
Usage: python3 -I credit_search.py "Ginkgo Bioworks" [--since 2023-01-01] [--max 50] [--extra 'JOURNAL:"PLoS*"']
Prints one PMCID per line (pipe into credit_roles.py via xargs)."""
import sys, json, time, argparse, urllib.parse, urllib.request

API = "https://www.ebi.ac.uk/europepmc/webservices/rest/search"
ap = argparse.ArgumentParser()
ap.add_argument("affiliation")
ap.add_argument("--since", default="2023-01-01")
ap.add_argument("--until", default=time.strftime("%Y-%m-%d"))
ap.add_argument("--max", type=int, default=50)
ap.add_argument("--extra", default="", help="extra Europe PMC query clause, ANDed")
a = ap.parse_args()

q = f'AFF:"{a.affiliation}" AND OPEN_ACCESS:y AND HAS_FT:y AND FIRST_PDATE:[{a.since} TO {a.until}]'
if a.extra: q += f" AND ({a.extra})"
cursor, seen = "*", 0
while seen < a.max:
    params = urllib.parse.urlencode({"query": q, "format": "json", "resultType": "lite",
                                     "pageSize": min(100, a.max - seen), "cursorMark": cursor})
    with urllib.request.urlopen(f"{API}?{params}", timeout=60) as r:
        d = json.load(r)
    rows = d.get("resultList", {}).get("result", [])
    if not rows: break
    for x in rows:
        if x.get("pmcid"):
            print(x["pmcid"]); seen += 1
            if seen >= a.max: break
    nxt = d.get("nextCursorMark")
    if not nxt or nxt == cursor: break
    cursor = nxt; time.sleep(0.5)
print(f"# query: {q} | hitCount={d.get('hitCount')} | printed={seen}", file=sys.stderr)
