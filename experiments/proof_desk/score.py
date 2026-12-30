"""One synthetic signed original per review. Catch requires that check, not just selection."""
from math import comb
from fractions import Fraction
from priority import BUDGETS,METHODS

def interval(n,total,k):
    """Exact 2.5/97.5% quantiles for a uniform sample without replacement."""
    q=[]; count=0
    for x in range(max(0,k-n+total),min(k,total)+1):
        count+=comb(total,x)*comb(n-total,k-x)
        while len(q)<2 and count*40 >= (1 if not q else 39)*comb(n,k):q.append(x)
    return q

def metric(items):
    items=list(items)
    return {key:sum(x[key] for x in items) for key in ('catch','delay','miss','unread','wrong')}
def grade(pack,answers,budgets=BUDGETS):
    d,qs=pack['decisions'],pack['queues']
    assert d.keys()==answers.keys()
    val={}; groups={}
    for i,v in d.items():
        if v['choice'] is None:continue
        y=answers[i]
        assert y['receipt'] is None or y['receipt']==y['signer']
        w=v['choice']!=y['signer']
        known=y['receipt'] is not None
        val[i]=dict(catch=int(w and known),delay=int(not w),unread=int(not known),
                    miss=int(w and not known),wrong=int(w))
    n=len(val)
    assert set(qs)==set(METHODS) and all(len(q)==n and set(q)==set(val) for q in qs.values())
    assert min(budgets)>0 and max(budgets)<=n
    pop=metric(val.values())
    for k in budgets:
        test={}
        for m in METHODS:
            test[m]=metric(val[i] for i in qs[m][:k])
            assert test[m]['catch']+test[m]['delay']+test[m]['miss']==k
        test['random']={key:round(float(Fraction(v*k,n)),3) for key,v in pop.items()}
        test['random_ranges']={name:interval(n,pop[name],k) for name in ['catch','delay']}
        groups[str(k)]=test
    return dict(eligible=n,holds=len(d)-n,total=pop,budgets=groups)
