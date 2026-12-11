#!/usr/bin/env python3
"""Quote Harvester (Champion Ledger tool) · M1 "Freight Lane" build ($0, public pages only).

Who holds the quote-attribution field on public vendor customer stories, and how fresh is each story?

Usage:
  python3 -I champion_ledger.py SOURCE LINK_REGEX [--lane logistics|pm|any] [--fresh-months 30]
                                [--max 20] [--show-names] [--include-undated]
  SOURCE = a story index page OR a sitemap XML (auto-detected). Sitemaps are sorted newest-first by <lastmod>.
  e.g. python3 -I champion_ledger.py https://www.easypost.com/case-study-sitemap.xml '^/case-studies/[a-z0-9-]+/?$' --lane logistics
       python3 -I champion_ledger.py https://www.smartsheet.com/customers '^/customers/[a-z0-9-]+$' --lane pm --fresh-months 0

Per story it prints: published date (from the page: JSON-LD datePublished, article:published_time, <time>),
age in months, and title-bearing attribution lines tagged by tier:
  EXEC     = CEO/Founder/President/Chief/VP/Owner/Partner/GM (above a Head-of seat; drop)
  LEAD     = Director/Head of/Senior Manager (Head-of band; keep)
  OPERATOR = Manager/Lead/Program/Project/Ops/... (keep)
  OTHER    = title present but none of the above
TARGET marks a LEAD/OPERATOR line whose title sits in the chosen lane (logistics or pm). That is the
Population Gate unit: share of fetched stories with >=1 TARGET line; the gate passes at >=40% (8/20).
Freshness (M1): stories older than --fresh-months are dropped from the prospect list (still counted in the gate).
Stories with no page date are flagged UNDATED and excluded from prospects unless --include-undated.
Names are hidden unless --show-names (keep names out of shared channels). ~1 request/sec."""
import re, sys, time, json, html, argparse, urllib.request, urllib.parse
from datetime import datetime, timezone
from collections import Counter

UA = {"User-Agent": "Mozilla/5.0 (research-lab; public pages only)"}
EXEC = re.compile(r"\b(ceo|cto|coo|cfo|cmo|cio|chief|founder|co-founder|cofounder|president|owner|partner|vp|v\.p\.|vice president|svp|evp|gm|general manager|managing director)\b", re.I)
LEAD = re.compile(r"\b(director|head of|senior manager|sr\.? manager)\b", re.I)
OPER = re.compile(r"\b(manager|lead|program|project|operations|ops|logistics|supply chain|fulfil?lment|warehouse|shipping|engineer|specialist|coordinator|analyst|planner|buyer|administrator|tpm|pmo)\b", re.I)
ROLEWORD = re.compile(EXEC.pattern + "|" + LEAD.pattern + "|" + OPER.pattern, re.I)
LANES = {
    "logistics": re.compile(r"\b(logistics|supply chain|fulfil?lment|warehous\w*|shipping|distribution|transportation|freight|parcel|carrier|inventory|operations|ops|trade compliance|foreign trade|customs|import|export)\b", re.I),
    "pm": re.compile(r"\b(projects?|programs?|programmes?|portfolios?|e?pmo|delivery|implementation|tpm)\b", re.I),
    "any": re.compile(r"."),
}
MONTHS = "January|February|March|April|May|June|July|August|September|October|November|December"
NOW = datetime.now(timezone.utc)

def get(url):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read().decode("utf-8", "replace")

def page_date(page):
    pats = [r'"datePublished"\s*:\s*"(\d{4}-\d{2}-\d{2})',
            r'property="article:published_time"\s+content="(\d{4}-\d{2}-\d{2})',
            r'content="(\d{4}-\d{2}-\d{2})[^"]*"\s+property="article:published_time"',
            r'<time[^>]+datetime="(\d{4}-\d{2}-\d{2})']
    for p in pats:
        m = re.search(p, page)
        if m: return datetime.strptime(m.group(1), "%Y-%m-%d").replace(tzinfo=timezone.utc)
    m = re.search(rf"\b({MONTHS}) (\d{{1,2}}), (20\d\d)\b", re.sub(r"<[^>]+>", " ", page))
    if m: return datetime.strptime(f"{m.group(1)} {m.group(2)} {m.group(3)}", "%B %d %Y").replace(tzinfo=timezone.utc)
    return None

def months_old(d):
    return None if d is None else (NOW.year - d.year) * 12 + (NOW.month - d.month)

def text_lines(page):
    page = re.sub(r"(?is)<(script|style|noscript|svg)[^>]*>.*?</\1>", " ", page)
    parts = re.split(r"(?i)<br\s*/?>|</?(?:p|div|span|li|h[1-6]|figcaption|cite|blockquote|footer|strong|em|b|a)[^>]*>", page)
    out = []
    for p in parts:
        t = html.unescape(re.sub(r"<[^>]+>", " ", p))
        t = re.sub(r"\s+", " ", t).strip(" -–—|•,")
        if 3 <= len(t) <= 110: out.append(t)
    return out

def tier(t):
    if EXEC.search(t): return "EXEC"
    if LEAD.search(t): return "LEAD"
    if OPER.search(t): return "OPERATOR"
    return "OTHER"

def hide_name(t):
    return re.sub(r"^([A-Z][\w.'’-]+(?:\s+[A-Z][\w.'’-]+){1,3})(\s*[,|–—-]\s*)", r"<name>\2", t)

NAME = r"[A-Z][\w.'’-]+(?:\s+[A-Z][\w.'’-]+){1,3}"
SEAT = re.compile(r"\b(manager|director|head|lead|specialist|coordinator|analyst|planner|buyer|engineer|administrator|officer|supervisor|associate|ceo|cto|coo|cfo|cmo|founder|co-founder|cofounder|president|vp|owner|partner|gm|chief|tpm|pmo)\b", re.I)
VERB = r"(?:explained|explains|said|says|shared|shares|noted|notes|added|adds|recalled|recalls|told|put it|commented|comments)"
INLINE = [re.compile(rf"\b(?:As|said|says|explained|explains|according to|shared|noted|adds|added)\s+({NAME}),\s+((?:the\s+)?[^.,“”\"]{{3,80}}?)(?:,|\s+{VERB}\b|\.|“|\")"),
          re.compile(rf"({NAME}),\s+((?:the\s+)?[^.,“”\"]{{3,80}}?),\s+{VERB}\b")]

def inline_attributions(page):
    t = re.sub(r"(?is)<(script|style|noscript|svg)[^>]*>.*?</\1>", " ", page)
    t = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", t)))
    out = []
    for rx in INLINE:
        for m in rx.finditer(t):
            name, title = m.group(1), m.group(2).strip()
            if name.split()[0] in ("As", "The", "At", "When", "With"): continue
            if SEAT.search(title): out.append(f"{name}, {title}")
    return out

def attributions(lines, page=""):
    hits, seen = [], set()
    for h in inline_attributions(page):
        if h.lower() not in seen: seen.add(h.lower()); hits.append(h)
    for i, t in enumerate(lines):
        if not ROLEWORD.search(t) or len(t.split()) > 14: continue
        if re.search(r"\[|case study|tips|guide|\bchose\b|\bmanages\b|\bhow\b|\bwhy\b|\bwith\b.*\bshipping\b", t, re.I): continue
        name_comma = re.match(rf"^{NAME}\s*[,|–—-]\s*\S", t)
        prev_name = i > 0 and re.fullmatch(NAME, lines[i - 1] or "")
        if not (name_comma or (prev_name and len(t.split()) <= 8 and ":" not in t)): continue
        if prev_name and not name_comma: t = f"{lines[i-1]}, {t}"
        if not SEAT.search(t.split(",", 1)[-1]): continue      # M1: a title must carry a seat noun (drops headings)
        key = t.lower()
        if key in seen: continue
        seen.add(key); hits.append(t)
    return hits

def story_links(source, link_regex):
    body = get(source); base = urllib.parse.urlsplit(source); out = []
    if "<urlset" in body[:2000] or source.endswith(".xml"):
        locs = re.findall(r"<url>\s*<loc>([^<]+)</loc>(?:\s*<lastmod>([^<]+)</lastmod>)?", body)
        locs.sort(key=lambda x: x[1] or "", reverse=True)       # newest first
        for loc, _ in locs:
            path = urllib.parse.urlsplit(loc).path
            if re.search(link_regex, path) and path not in out: out.append(path)
    else:
        for h in re.findall(r'href="([^"#?]+)', body):
            path = urllib.parse.urlsplit(urllib.parse.urljoin(source, h.strip())).path
            if re.search(link_regex, path) and path.rstrip("/") != base.path.rstrip("/") and path not in out:
                out.append(path)
    return base, out

ap = argparse.ArgumentParser()
ap.add_argument("source"); ap.add_argument("link_regex")
ap.add_argument("--lane", choices=list(LANES), default="any")
ap.add_argument("--fresh-months", type=int, default=30, help="0 = no freshness filter")
ap.add_argument("--max", type=int, default=20); ap.add_argument("--show-names", action="store_true")
ap.add_argument("--include-undated", action="store_true")
a = ap.parse_args()
base, links = story_links(a.source, a.link_regex)
links = links[: a.max]
lane = LANES[a.lane]
per, fetched = [], 0
for path in links:
    try:
        page = get(f"{base.scheme}://{base.netloc}{path}")
        per.append((path, page_date(page), attributions(text_lines(page), page))); fetched += 1
    except Exception as e:
        print(json.dumps({"story": path, "error": str(e)}))
    time.sleep(1)
freq = Counter(h.lower() for _, _, hs in per for h in set(hs))       # drop nav/footer boilerplate
boiler = {k for k, c in freq.items() if fetched >= 3 and c / fetched >= 0.4}
tally = Counter(); gate_hits = 0; prospects_stories = 0; ages = []
for path, d, hits in per:
    hits = [h for h in hits if h.lower() not in boiler]
    age = months_old(d); ages.append(age)
    rows = []
    for h in hits:
        t = tier(h); title = h.split(",", 1)[1] if "," in h else h
        target = t in ("LEAD", "OPERATOR") and bool(lane.search(title))
        tally[t] += 1; tally["TARGET"] += target
        rows.append((t, target, h))
    has_target = any(r[1] for r in rows); gate_hits += has_target
    fresh = (a.fresh_months == 0) or (age is not None and age <= a.fresh_months) or (age is None and a.include_undated)
    eligible = has_target and fresh; prospects_stories += eligible
    shown = [f"{t}{'*TARGET' if tg else ''}: {h if a.show_names else hide_name(h)}" for t, tg, h in rows]
    print(json.dumps({"story": path, "published": d.date().isoformat() if d else "UNDATED", "age_months": age,
                      "fresh": fresh, "prospect_eligible": eligible, "attributions": shown}, ensure_ascii=False))
share = round(gate_hits / fetched, 2) if fetched else None
dated = [d.date() for _, d, _ in per if d]
top_date, top_n = Counter(dated).most_common(1)[0] if dated else (None, 0)
stamped = bool(dated) and top_n / len(dated) >= 0.5        # M1: one date on >=50% of stories = site re-stamp, not publish date
print(json.dumps({"summary": {"tool": "Quote Harvester M1", "lane": a.lane, "stories_fetched": fetched,
      "tiers": {k: tally[k] for k in ("EXEC", "LEAD", "OPERATOR", "OTHER")}, "target_lines": tally["TARGET"],
      "stories_with_target": gate_hits, "population_share": share,
      "population_gate": None if share is None else ("PASS" if share >= 0.40 else "FAIL"),
      "undated_stories": sum(1 for x in ages if x is None),
      "date_stamped": stamped, "stamp_date": top_date.isoformat() if stamped else None,
      "fresh_window_months": a.fresh_months, "prospect_eligible_stories": prospects_stories,
      "note": "DATES UNRELIABLE: prove freshness with Key B (current seat), not page date" if stamped else ""}}))
