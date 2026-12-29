"""Evidence Triangulator v2. Local snapshots only. No network or dependencies."""
import argparse, hashlib, html, json, re, unicodedata
from datetime import date, datetime
from pathlib import Path
from urllib.parse import urlsplit
from html.parser import HTMLParser


def require(ok, reason='invalid record'):
    if not ok:
        raise ValueError(reason)


def string(v):
    require(isinstance(v, str) and v.strip(), 'expected nonempty string')
    return v.strip()


def norm(v):
    return ' '.join(unicodedata.normalize('NFC', string(v)).casefold().split())


def day(v):
    require(re.fullmatch(r'\d{4}-\d\d-\d\d', string(v)), 'expected YYYY-MM-DD')
    return date.fromisoformat(v)


def host(url):
    u = urlsplit(string(url))
    require(u.scheme == 'https' and u.hostname and not u.username and
            not re.search(r'[\s<>\\()\x00-\x1f]', url), 'unsafe source URL')
    return u.hostname


def many(x):
    require(isinstance(x, list) and x, 'expected nonempty list')
    return x


class Patent(HTMLParser):
    def __init__(self):
        super().__init__()
        self.fields = {}
        self.key = None

    def handle_starttag(self, tag, attrs):
        k = dict(attrs).get('itemprop')
        if (tag, k) in [('dd','inventor'), ('dd','publicationNumber'), ('time','publicationDate')]:
            self.key = k

    def handle_data(self, data):
        if self.key and data.strip():
            self.fields.setdefault(self.key, []).append(data.strip())

    def handle_endtag(self, tag):
        if tag in ('time','dd'):
            self.key = None


def author(name, ids=None, addresses=()):
    return dict(name=string(name), ids=ids or {}, addresses=list(addresses))


def parse(kind, raw):
    if kind == 'patent':
        p = Patent()
        p.feed(raw.decode())
        p.close()
        f = p.fields
        pid = f['publicationNumber'][0]
        require(re.fullmatch('[A-Z]{2}[0-9A-Z]+', pid))
        return [('inventor', pid, f['publicationDate'][0], 'https://patents.google.com/patent/'+pid+'/en',
                 [author(n) for n in many(f['inventor'])])]
    x = json.loads(raw)
    if kind in ('commit','pr'):
        url = x['html_url']
        require(host(url) == 'github.com')
        if kind == 'pr':
            require(url.endswith('/pull/'+str(x['number'])))
            a = x['user']
            role, dt, name = 'opened PR', x['created_at'], a['login']
        else:
            require(re.fullmatch('[0-9a-f]{40}', x['sha']) and url.endswith('/commit/'+x['sha']))
            a = x['author'] or {}
            b = x['commit']['author']
            role, dt, name = 'authored commit', b['date'], b['name']
        stamp = datetime.fromisoformat(dt.replace('Z','+00:00'))
        require(stamp.tzinfo is not None)
        return [(role, url, stamp.date().isoformat(), url, [author(name, {'github':string(a['login'])} if a else {})])]
    if kind == 'pubmed':
        result = []
        for r in many(x['resultList']['result']):
            if r['source'] != 'MED':
                continue
            require(string(r['pmid']).isdigit())
            persons = []
            for a in many(r['authorList']['author']):
                if 'lastName' not in a:
                    continue
                oid = a.get('authorId') or {}
                ids = {'orcid':string(oid['value'])} if oid.get('type')=='ORCID' else {}
                addresses = [string(e['affiliation']) for e in a.get('authorAffiliationDetailsList',{}).get('authorAffiliation',[])]
                persons.append(author((a.get('firstName') or '')+' '+string(a['lastName']), ids, addresses))
            result.append(('author',r.get('doi') or 'pmid:'+r['pmid'],r['firstPublicationDate'],
                           'https://pubmed.ncbi.nlm.nih.gov/'+r['pmid']+'/', many(persons)))
        return many(result)
    if kind == 'biorxiv':
        out = []
        for r in many(x['collection']):
            names = [author(' '.join(reversed(n.strip().split(', ',1)))) for n in string(r['authors']).split(';') if n.strip()]
            for a in names:
                if r.get('author_corresponding') and r.get('author_corresponding_institution') and norm(a['name']) == norm(r['author_corresponding']):
                    a['addresses'] = [string(r['author_corresponding_institution'])]
            doi = string(r['doi'])
            require(doi.startswith('10.1101/'))
            out.append(('author',doi,r['date'],'https://doi.org/'+doi,many(names)))
        return out
    if kind == 'patent-scrape':
        require(x.get('success') is True)
        d = x['data']
        u = d['metadata']['sourceURL']
        require(host(u)=='patents.google.com')
        md = d['markdown'].split('## Description')[0]
        pid = re.search(r'Publication number\s+([A-Z]{2}[0-9A-Z]+)\s',md)[1]
        require('/patent/'+pid+'/' in u)
        dt = re.search(r'Publication date\s+(\d{4}-\d{2}-\d{2})',md)[1]
        block = re.search(r'\nInventor\n(.*?)\n(?:Current Assignee|Original Assignee|Priority date)',md,re.S)[1]
        return [('inventor', pid, dt, u, many([author(n) for n in block.splitlines() if n.strip()]))]
    if kind == 'firecrawl':
        require(x.get('success') is True)
        d = x['data']
        u = d['metadata']['sourceURL']
        return [('mention', u, None, u, string(d['markdown']))]
    raise ValueError('unsupported source')


def judge(c, event):
    role, work, dt, url, people = event
    host(url)
    names = {norm(n) for n in many(c['names'])}
    if role == 'mention':
        hit = any(re.search(r'(?<!\w)'+re.escape(n)+r'(?!\w)', norm(people)) for n in names)
        return ('context' if hit else 'unknown', 'text only, no personal credit')
    if role != c['role'] or string(work).casefold() != string(c['work']).casefold():
        return 'irrelevant', 'different work or role'
    when = day(dt)
    matches = [p for p in people if norm(p['name']) in names]
    if len(matches) != 1:
        return ('ambiguous' if matches else 'unknown'), 'multiple or missing byline matches'
    if not day(c['start']) <= when <= day(c['end']):
        return 'conflict', 'event outside inclusive claim window'
    p = matches[0]
    common = c.get('ids',{}).keys() & p['ids'].keys()
    if common:
        for k in common:
            if k == 'orcid':
                require(re.fullmatch(r'(?:\d{4}-){3}\d{3}[\dX]', p['ids'][k]), 'invalid ORCID format')
                total = 0
                for digit in p['ids'][k].replace('-', '')[:-1]:
                    total = (total + int(digit))*2
                require('0123456789X'[(12-total%11)%11] == p['ids'][k][-1], 'invalid ORCID check digit')
            if norm(c['ids'][k]) != norm(p['ids'][k]):
                return 'conflict', 'stable identifier mismatch'
        return 'verified', 'matched '+','.join(sorted(common))
    if role == 'inventor' and c.get('inventor_bridge'):
        bridge = c['inventor_bridge']
        # Human-reviewed, dated independent institutional source supplied by reviewer.
        host(bridge['url'])
        require(host(bridge['url']) != host(url) and day(bridge['date']) <= day(c['end']))
        require(bridge['work']==work and norm(bridge['name'])==norm(p['name']))
        if (bridge['reviewed'] is True and norm(bridge['affiliation'])==norm(c['affiliation'])
            and norm(bridge['collaborator']) not in names and any(
                norm(a['name'])==norm(bridge['collaborator']) for a in people)):
            return 'verified', 'listed inventor and reviewer-attested dated institutional bridge'
    colleague = c.get('collaborator')
    address = c.get('affiliation')
    if (address and colleague and norm(colleague) not in names and
        any(norm(address) in [norm(t) for t in a.split(',') if t.strip()] for a in p['addresses']) and
        any(norm(other['name']) == norm(colleague) for other in people if other is not p)):
        return 'verified', 'author-specific affiliation and collaborator'
    return 'ambiguous', 'name without sufficient identity anchors'


def analyze(c, feeds):
    require(day(c['start']) <= day(c['end']), 'reversed interval')
    string(c['work'])
    string(c['role'])
    for n in many(c['names']):
        string(n)
    rows = []
    for kind, raw in feeds:
        digest = hashlib.sha256(raw).hexdigest()
        try:
            batch = []
            for event in parse(kind, raw):
                status, reason = judge(c, event)
                batch.append(dict(source=kind, sha256=digest, status=status, reason=reason,
                                  role=event[0], work=event[1], date=event[2], url=event[3]))
            rows.extend(batch)
        except (KeyError, IndexError, TypeError, ValueError, AttributeError, RecursionError) as exc:
            rows.append(dict(source=kind, sha256=digest, status='invalid', reason=type(exc).__name__))
    unique = [json.loads(s) for s in sorted({json.dumps(r,sort_keys=True) for r in rows})]
    statuses = {r['status'] for r in unique}
    verdict = next((v for v in ['conflict','verified','ambiguous'] if v in statuses),'unknown')
    return dict(claim=c, verdict=verdict, verified_works=int(verdict=='verified'), records=unique)


def render(result, web):
    def esc(s):
        if web:
            return html.escape(str(s))
        return re.sub(r'([\\*\[\]_`#|])',r'\\\1',html.escape(' '.join(str(s).splitlines())))
    c = result['claim']
    title = esc(f"{c['names'][0]} · {c['role']} · {c['work']}")
    headline = esc(f"{result['verdict']} · {c['start']} to {c['end']}")
    lines = ['<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>Evidence packet</title><style>body{font:17px/1.6 system-ui;max-width:48rem;margin:5% auto;padding:1rem;overflow-wrap:anywhere;color:#153346}article{border-top:1px solid #abc;padding:1rem 0}small{display:block;color:#526573}</style><h1>'+title+'</h1><h2>'+headline+'</h2>' if web else '# '+title+'\n\n**'+headline+'**']
    if c.get('synthetic') is True:
        lines.append('<strong>Synthetic example. Links are placeholders.</strong>' if web else '**Synthetic example. Links are placeholders.**')
    for r in result['records']:
        text = esc(' · '.join(str(r.get(k) or '') for k in ('source','date','status','reason')))
        url = r.get('url')
        if url:
            host(url)
            text += (' <a href="'+html.escape(url)+'">Record</a>' if web else ' [Record](<'+url+'>)')
        lines.append('<article>'+text+'<small>'+r['sha256']+'</small></article>' if web else '- '+text+'  \n  `'+r['sha256']+'`')
    return '\n\n'.join(lines)+'\n'


def replay(path):
    data = json.loads(path.read_bytes())
    feeds = []
    for f in many(data['feeds']):
        target = (path.parent / f['file']).resolve()
        require(target.is_relative_to(path.parent.resolve()), 'outside snapshot folder')
        raw = target.read_bytes()
        require(hashlib.sha256(raw).hexdigest()==f['sha256'], 'snapshot hash mismatch')
        feeds.append((f['kind'],raw))
    return analyze(data['claim'],feeds)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('manifest',type=Path)
    parser.add_argument('output',type=Path)
    args = parser.parse_args()
    try:
        result = replay(args.manifest)
        args.output.mkdir(exist_ok=True, parents=True)
        for suffix, body in [('html',render(result,True)),('md',render(result,False)),('json',json.dumps(result,indent=2))]:
            (args.output/('packet.'+suffix)).write_text(body, encoding='utf-8')
        print(result['verdict'])
    except (OSError,KeyError,TypeError,AttributeError,ValueError) as exc:
        parser.error(str(exc))
