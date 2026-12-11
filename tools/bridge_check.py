#!/usr/bin/env python3
"""Credit Line steps 3-4 ($0): bridge + persistence check for one ORCID, via free public APIs.
Usage: python3 -I bridge_check.py 0000-0000-0000-0000 [--since 2022-01-01]
Sources: OpenAlex works (keyless, shared free budget) + ORCID public employments.
Prints JSON: works in window, first/last date, persistence (>=2 works >=12 months apart),
distinct research fields of those works (bridge proxy), coauthor institutions, ORCID employments.
The bridge verdict stays a HUMAN call on the printed evidence; the fields list is only a proxy."""
import sys, json, time, argparse, urllib.request
from datetime import date

def get(url, headers=None):
    req = urllib.request.Request(url, headers={"User-Agent": "credit-line-lab/0.1", **(headers or {})})
    for i in range(4):
        try:
            with urllib.request.urlopen(req, timeout=60) as r: return json.load(r)
        except Exception as e:
            err = e; time.sleep(3 * (i + 1))
    raise err

ap = argparse.ArgumentParser(); ap.add_argument("orcid"); ap.add_argument("--since", default="2022-01-01")
a = ap.parse_args()
works = get(f"https://api.openalex.org/works?filter=author.orcid:{a.orcid},from_publication_date:{a.since}"
            f"&per-page=50&sort=publication_date:desc").get("results", [])
rows, fields, insts = [], set(), set()
for w in works:
    f = ((w.get("primary_topic") or {}).get("field") or {}).get("display_name")
    if f: fields.add(f)
    pos = ""
    for au in w.get("authorships", []):
        oid = ((au.get("author") or {}).get("orcid") or "")
        if oid.endswith(a.orcid): pos = au.get("author_position", "")
        for ins in au.get("institutions", []): insts.add(ins.get("display_name"))
    rows.append({"date": w.get("publication_date"), "title": (w.get("title") or "")[:120],
                 "field": f, "position": pos, "doi": w.get("doi")})
dates = sorted(date.fromisoformat(r["date"]) for r in rows if r["date"])
persist = len(dates) >= 2 and (dates[-1] - dates[0]).days >= 365
# Operators publish a few papers a year. A flood means misattributed works or a PI, not a builder-operator.
noise = len(rows) >= 40 or len(fields) >= 6
emp = []
try:
    e = get(f"https://pub.orcid.org/v3.0/{a.orcid}/employments", {"Accept": "application/json"})
    for g in e.get("affiliation-group", []):
        for s in g.get("summaries", []):
            x = s.get("employment-summary", {})
            emp.append({"org": (x.get("organization") or {}).get("name"), "role": x.get("role-title"),
                        "start": ((x.get("start-date") or {}).get("year") or {}).get("value"),
                        "end": ((x.get("end-date") or {}).get("year") or {}).get("value")})
except Exception as ex:
    emp = [{"error": str(ex)}]
print(json.dumps({"orcid": a.orcid, "works_in_window": len(rows), "first": str(dates[0]) if dates else None,
                  "last": str(dates[-1]) if dates else None, "persistence_pass": persist,
                  "identity_noise_flag": noise,
                  "distinct_fields": sorted(fields), "coauthor_institutions": sorted(i for i in insts if i)[:25],
                  "orcid_employments": emp, "works": rows[:15]}, ensure_ascii=False, indent=1))
