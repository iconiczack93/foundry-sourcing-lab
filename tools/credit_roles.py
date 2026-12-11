#!/usr/bin/env python3
"""Credit Line micro-test helper ($0). Usage: python3 -I credit_roles.py PMCID [PMCID...]
Fetches Europe PMC full-text JATS XML and prints, per author: name, ORCID, affiliation text,
and CRediT roles (from <role> tags or the 'Author contributions' statement)."""
import sys, re, json, time, urllib.request
import xml.etree.ElementTree as ET

BASE = "https://www.ebi.ac.uk/europepmc/webservices/rest/{}/fullTextXML"
def fetch(pmcid):
    for attempt in range(5):
        try:
            with urllib.request.urlopen(BASE.format(pmcid), timeout=60) as r:
                return r.read()
        except Exception as e:
            time.sleep(3 * (attempt + 1)); err = e
    raise err

def text(el): return " ".join("".join(el.itertext()).split()) if el is not None else ""

def parse(pmcid):
    root = ET.fromstring(fetch(pmcid))
    affs = {a.get("id"): text(a) for a in root.iter("aff")}
    out = []
    for c in root.iter("contrib"):
        if c.get("contrib-type") not in (None, "author"): continue
        n = c.find("name")
        name = (text(n.find("given-names")) + " " + text(n.find("surname"))).strip() if n is not None else text(c)
        orcid = next((text(i) for i in c.iter("contrib-id") if "orcid" in (i.get("contrib-id-type") or "")), "")
        aff = [affs.get(x.get("rid"), "") for x in c.iter("xref") if x.get("ref-type") == "aff"]
        aff += [text(a) for a in c.findall("aff")]
        roles = [x.strip() for r in c.findall("role") for x in re.split(r"[,;]", text(r)) if x.strip()]
        if any("editor" in r.lower() for r in roles): continue
        out.append({"name": name, "orcid": orcid, "aff": [a for a in aff if a], "roles": roles})
    # Fallback: free-text contribution statement (CRediT lines like "Project administration: A.B., C.D.")
    stmt = ""
    for fn in root.iter("fn"):
        if fn.get("fn-type") in ("con", "con-statement") or "author contribution" in text(fn)[:80].lower():
            stmt = text(fn); break
    if not stmt:
        for sec in root.iter("sec"):
            t = sec.find("title")
            if t is not None and "author contribution" in text(t).lower():
                stmt = text(sec); break
    return {"pmcid": pmcid, "authors": out, "contribution_statement": stmt[:1500]}

if __name__ == "__main__":
    for p in sys.argv[1:]:
        try: print(json.dumps(parse(p), ensure_ascii=False))
        except Exception as e: print(json.dumps({"pmcid": p, "error": str(e)}))
        time.sleep(1)
