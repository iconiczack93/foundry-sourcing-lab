from unittest import TestCase
from itertools import combinations
from copy import deepcopy
import random
from priority import inspect,predict,METHODS
from world import draw
from score import grade,metric,interval
from errata import v5

class QueueTests(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cases,cls.answers=draw(829524,240)
        cls.p=predict(cls.cases['regular'])
        cls.cid=cls.p['queues']['desk'][0]
    def first(self):return deepcopy(self.cases['regular'][self.cid])
    def test_intact(self):
        for g,cases in self.cases.items():
            res=predict(cases)
            links=[c for c,x in cases.items() if v5.evaluate(x['row']['case'])['after']['selected']]
            self.assertTrue(0<len(links)<len(cases))
            for m in METHODS:self.assertCountEqual(links,res['queues'][m])
            for c,x in cases.items():
                self.assertEqual(v5.evaluate(x['row']['case'])['after']['selected'],res['decisions'][c]['choice'])
    def test_prediction_pure(self):
        a=deepcopy(self.cases['regular']);predict(a);self.assertEqual(self.cases['regular'],a)
    def test_ignores_card_and_source_order(self):
        rng=random.Random(62)
        for i in self.p['queues']['arrival']:
            x=deepcopy(self.cases['regular'][i])
            for field in ('claims','profiles','sources'):rng.shuffle(x['row']['case'][field])
            rng.shuffle(x['cards'])
            self.assertEqual(inspect(x),self.p['decisions'][i])
    def test_other_duties_are_irrelevant(self):
        x=self.first();p=inspect(x)
        x['cards'].append(dict(x['work'],profile=p['choice'],desk='Other'))
        x['cards'][-1]['role']='Unrelated'
        self.assertEqual(p['signal'],inspect(x)['signal'])
        self.assertEqual(p['ignored']+1,inspect(x)['ignored'])
    def test_conflicting_cards(self):
        x=self.first();p=inspect(x)
        x['cards'].append(dict(x['work'],profile=p['choice'],desk='Other'))
        self.assertEqual('missing',inspect(x)['signal'])
    def test_no_slip_no_conflict(self):
        x=self.first();x['slip']=None
        self.assertEqual('missing',inspect(x)['signal'])
    def test_choice_even_when_desk_changes(self):
        x=self.first();p=inspect(x);x['slip']=p['card']
        self.assertEqual(inspect(x)['signal'],'agrees');self.assertEqual(p['choice'],inspect(x)['choice'])
    def test_unavailable_does_not_count(self):
        a=deepcopy(self.answers['regular'])
        g=grade(self.p,a)
        for y in a.values():y['receipt']=None
        current=grade(self.p,a)
        self.assertGreater(g['total']['catch'],0);self.assertEqual(current['total']['catch'],0)
        self.assertEqual(g['total']['delay'],current['total']['delay'])
        self.assertEqual(current['total']['miss'],g['total']['wrong'])
    def test_forbid_label(self):
        x=self.first();x['signer']='p1'
        with self.assertRaises(v5.Invalid):inspect(x)
    def test_incomplete_key(self):
        a=deepcopy(self.answers['regular']);a.pop(self.cid)
        with self.assertRaises(AssertionError):grade(self.p,a)
    def test_repeated_review(self):
        p=deepcopy(self.p);p['queues']['copy'][2]=p['queues']['copy'][0]
        with self.assertRaises(AssertionError):grade(p,self.answers['regular'])
    def test_generator_reusable(self):
        self.assertEqual(metric(dict(catch=i,miss=0,delay=1-i,unread=0,wrong=i) for i in [0,1]),
                         dict(catch=1,miss=0,delay=1,unread=0,wrong=1))
    def test_null_exact(self):
        for n in range(2,10):
            for t in range(n+1):
                for k in range(1,n+1):
                    a=sorted(sum(j<t for j in indexes) for indexes in combinations(range(n),k))
                    self.assertEqual(interval(n,t,k),[a[(len(a)*p-1)//40] for p in [1,39]])
    def test_excess_budget(self):
        with self.assertRaises(AssertionError):grade(self.p,self.answers['regular'],(500,))
