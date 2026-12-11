#!/usr/bin/env python3
"""Builder-administrator signature filter. Usage:
  python3 -I credit_roles.py PMC... | python3 -I signature_filter.py "Ginkgo|Opentrons|Recursion"
PASS = author affiliated with a target company (regex) AND has 'Project administration'
AND >=1 build role (Software, Methodology, Resources, Investigation, Data curation, Validation)
AND NOT a PI pattern (Supervision or Funding acquisition)."""
import sys, json, re
target = re.compile(sys.argv[1], re.I)
BUILD = {"software", "methodology", "resources", "investigation", "data curation", "validation"}
PI = {"supervision", "funding acquisition"}
for line in sys.stdin:
    line = line.strip()
    if not line: continue
    o = json.loads(line)
    if "error" in o: print(f"{o['pmcid']}\tERROR\t{o['error']}"); continue
    roled = [a for a in o["authors"] if a["roles"]]
    if not roled:
        print(f"{o['pmcid']}\tNO_STRUCTURED_ROLES\t(statement: {'yes' if o['contribution_statement'] else 'no'})"); continue
    for a in o["authors"]:
        aff = " | ".join(a["aff"])
        if not target.search(aff): continue
        r = {x.lower() for x in a["roles"]}
        has_pa = "project administration" in r
        build = sorted(r & BUILD); pi = sorted(r & PI)
        verdict = "PASS" if has_pa and build and not pi else ("PI_NOISE" if has_pa and pi else "NO_SIGNATURE")
        print(f"{o['pmcid']}\t{verdict}\t{a['name']}\t{a['orcid'] or '-'}\t{';'.join(a['roles'])}")
