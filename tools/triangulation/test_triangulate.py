import copy, hashlib, itertools, json, random, tempfile, unittest
from datetime import date, timedelta
from pathlib import Path
from unittest.mock import patch
from triangulate import analyze, norm, parse, render, replay

OID = '0000-0000-0000-0001'
C = dict(synthetic=True,names=['Alpha Fixture'], role='author', work='10.1101/synthetic-fixture',start='2024-01-01',
         end='2024-12-31', ids={'orcid':OID}, affiliation='Example Lab', collaborator='Beta Sample')
A = dict(firstName='Alpha',lastName='Fixture',authorId=dict(type='ORCID',value=OID),
         authorAffiliationDetailsList={'authorAffiliation':[dict(affiliation='Example Lab, Town')]})
B = dict(firstName='Beta',lastName='Sample')
P = dict(source='MED',pmid='123456',doi=C['work'],firstPublicationDate='2024-02-29',authorList={'author':[A,B]})
BIO = dict(collection=[dict(authors='Fixture, Alpha; Sample, Beta',author_corresponding='Alpha Fixture',
        author_corresponding_institution='Example Lab',doi=C['work'],date='2024-01-01')])
WEB = dict(success=True,data=dict(markdown='Alpha Fixture led everything',metadata=dict(sourceURL='https://example.org/report')))
URL = 'https://github.com/example/demo'
PR = dict(user=dict(login='fixture-alpha'),number=4,html_url=URL+'/pull/4',created_at='2024-02-01T01:00:00Z')
COM = dict(author=dict(login='fixture-alpha'),sha='a'*40,html_url=URL+'/commit/'+'a'*40,
           commit=dict(author=dict(name='Alpha Fixture',date=PR['created_at'])))
PAT = b'<dd itemprop="publicationNumber">US123A1</dd><dd itemprop="inventor">Alpha Fixture</dd><dd itemprop="inventor">Beta Sample</dd><time itemprop="publicationDate">2024-02-01</time>'
IC = dict(C,role='inventor',work='US123A1',inventor_bridge=dict(url='https://example.org/research',
          date='2024-03-01',name='Alpha Fixture',affiliation='Example Lab',collaborator='Beta Sample',work='US123A1',reviewed=True))

def feed(kind,x):
    return kind,json.dumps(x).encode()

def paper(**kw):
    return feed('pubmed',dict(resultList=dict(result=[dict(P,**kw)])))

def check(c,*fs):
    return analyze(c,fs)['verdict']

def fixtures(root):
    root.mkdir(exist_ok=True)
    fs = []
    for kind,raw in [paper(),feed('biorxiv',BIO),feed('firecrawl',WEB)]:
        name=kind+'.json'
        (root/name).write_bytes(raw)
        fs.append(dict(kind=kind,file=name,sha256=hashlib.sha256(raw).hexdigest()))
    path=root/'manifest.json'
    path.write_text(json.dumps(dict(claim=C,feeds=fs),indent=2))
    return path


class Credit(unittest.TestCase):
    def test_orcid(self):
        self.assertEqual(check(dict(C,affiliation=None),paper()),'verified')
    def test_conflict_overrides(self):
        wrong = dict(A,authorId=dict(type='ORCID',value='0000-0000-0000-001X'))
        self.assertEqual(check(C,paper(),paper(authorList={'author':[wrong,B]})),'conflict')
    def test_bad_orcid(self):
        bad = OID[:-1]+'0'
        a = dict(A,authorId=dict(type='ORCID',value=bad))
        self.assertEqual(check(dict(C,ids={'orcid':bad}),paper(authorList={'author':[a,B]})),'unknown')
    def test_mixed_feed(self):
        mixed = feed('pubmed',dict(resultList=dict(result=[dict(source='PPR'),P])))
        self.assertEqual(check(C,mixed),'verified')
    def test_collision(self):
        self.assertEqual(check(C,paper(authorList={'author':[A,A,B]})),'ambiguous')
    def test_detached_address(self):
        self.assertEqual(check(C,paper(authorList={'author':[dict(A,authorId=None,authorAffiliationDetailsList={}),dict(B,authorAffiliationDetailsList=A['authorAffiliationDetailsList'])]})),'ambiguous')
    def test_name_only(self):
        self.assertEqual(check(dict(C,ids={},collaborator=None),paper()),'ambiguous')
    def test_partial_address(self):
        self.assertEqual(check(dict(C,ids={},affiliation='Lab'),paper()),'ambiguous')
    def test_initial(self):
        self.assertEqual(check(dict(C,names=['A Fixture']),paper()),'unknown')
    def test_wrong_work(self):
        self.assertEqual(check(C,paper(doi='10.1101/other')),'unknown')
    def test_preprint(self):
        self.assertEqual(check(C,feed('biorxiv',BIO)),'verified')
    def test_unrelated_correspondent(self):
        b=copy.deepcopy(BIO)
        b['collection'][0]['author_corresponding']='Beta Sample'
        self.assertEqual(check(C,feed('biorxiv',b)),'ambiguous')
    def test_web(self):
        self.assertEqual(check(C,feed('firecrawl',WEB)),'unknown')
    def test_patent(self):
        self.assertEqual(check(IC,('patent',PAT)),'verified')
    def test_assignee(self):
        self.assertEqual(check(IC,('patent',PAT.replace(b'inventor',b'assignee'))),'unknown')
    def test_truthiness(self):
        for v in [1,'true',[],False,None]:
            self.assertEqual(check(dict(IC,inventor_bridge=dict(IC['inventor_bridge'],reviewed=v)),('patent',PAT)),'ambiguous')
    def test_scrape(self):
        d=dict(markdown='Publication number\n\nUS123A1\nInventor\nAlpha Fixture\nBeta Sample\nCurrent Assignee\nX\nPublication date\n2024-02-01',metadata={'sourceURL':'https://patents.google.com/patent/US123A1/en'})
        self.assertEqual(check(IC,feed('patent-scrape',dict(success=True,data=d))),'verified')
    def test_commit(self):
        self.assertEqual(check(dict(C,role='authored commit',work=COM['html_url'],ids=dict(github='fixture-alpha')),feed('commit',COM)),'verified')
    def test_pr(self):
        self.assertEqual(check(dict(C,role='opened PR',work=PR['html_url'],names=['fixture-alpha'],ids=dict(github='fixture-alpha')),feed('pr',PR)),'verified')
    def test_reviewer(self):
        self.assertEqual(check(dict(C,role='opened PR',work=PR['html_url'],names=['fixture-alpha'],ids=dict(github='fixture-alpha')),feed('pr',dict(PR,user=dict(login='fixture-beta'),requested_reviewers=[PR['user']]))),'unknown')
    def test_bad_date(self):
        self.assertEqual(check(C,paper(firstPublicationDate='2024-02-31')),'unknown')
    def test_reversed(self):
        with self.assertRaises(ValueError):
            analyze(dict(C,start='2025-01-01'),[])
    def test_escape(self):
        x=analyze(dict(C,names=['<script>alert(1)</script>']),[feed('firecrawl',WEB)])
        for mode in (True,False):
            self.assertNotIn('<script>',render(x,mode))
    def test_bad_url(self):
        self.assertEqual(analyze(C,[feed('firecrawl',dict(success=True,data=dict(markdown='Alpha Fixture',metadata=dict(sourceURL='javascript:alert'))))])['records'][0]['status'],'invalid')
    def test_offline(self):
        with tempfile.TemporaryDirectory() as t,patch('socket.socket',side_effect=AssertionError):
            path=fixtures(Path(t))
            self.assertEqual(replay(path),replay(path))
            self.assertEqual(replay(path)['verified_works'],1)
            (Path(t)/'pubmed.json').write_bytes(b'{}')
            with self.assertRaisesRegex(ValueError,'hash mismatch'):
                replay(path)


class Properties(unittest.TestCase):
    def test_order_and_mirrors(self):
        fs=[paper(),feed('biorxiv',BIO),feed('firecrawl',WEB),('pubmed',b'!')]
        expected=analyze(C,fs)
        for seq in itertools.permutations(fs):
            self.assertEqual(analyze(C,seq+seq),expected)
    def test_dates(self):
        for n in range(-100,500):
            dt=date(2024,1,1)+timedelta(days=n)
            self.assertEqual(check(C,paper(firstPublicationDate=str(dt))),'verified' if dt.year==2024 else 'conflict')
    def test_malformed(self):
        rng=random.Random(422)
        for k in ['pr','commit','patent','pubmed','biorxiv','firecrawl','patent-scrape']:
            for v in [None,{},[],0,True,'yes',{'success':1}]+[rng.randbytes(31) for _ in range(100)]:
                self.assertEqual(check(C,(k,v if isinstance(v,bytes) else json.dumps(v).encode())),'unknown')
    def test_normalization(self):
        rng=random.Random(22)
        for _ in range(500):
            s=''.join(rng.choices('Áöşł Z\tİß',k=18))
            self.assertEqual(norm(norm(s)),norm(s))
    def test_remove_anchors(self):
        for i,j,k in itertools.product([0,1],repeat=3):
            c=dict(C,ids=C['ids'] if i else {},affiliation=C['affiliation'] if j else None,collaborator='Beta Sample' if k else None)
            self.assertEqual(check(c,paper()),'verified' if i or (j and k) else 'ambiguous')
