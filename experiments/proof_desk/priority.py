"""Python 3.10+. Assign a reading order. No write path for Namesakes choices."""
from guard import assess
from errata import v5

METHODS=('arrival','copy','thin','any','scoped','listed','desk','contrast')
BUDGETS=(12,32,64)
def inspect(case):
    v5._schema(case,'row work slip cards listed')
    row=case['row']
    v5._schema(row,'case context')
    old=v5.evaluate(row['case'])
    pick=old['after']['selected']
    if pick is None:return dict(choice=None,reason=old['after']['reason'])
    g=assess(row)
    assert g['choices']['namesakes']==pick
    work=case['work']
    v5._schema(work,'role shift day')
    v5.require(work['day']==row['case']['as_of'],'wrong job date')
    v5.require(type(case['listed']) is bool,'catalog status')
    others={}
    roster={r['id'] for r in row['case']['profiles']}
    related=[]
    for entry in case['cards']:
        v5._schema(entry,'day role shift profile desk')
        v5.require(entry['profile'] in roster,'unknown profile')
        if entry['profile']==pick:related.append(entry)
        elif all(entry[k]==v for k,v in work.items()):
            others.setdefault(entry['profile'],set()).add(entry['desk'])
    applicable={e['desk'] for e in related if all(e[k]==v for k,v in work.items())}
    match=next(iter(applicable)) if len(applicable)==1 else None
    slip=case['slip']
    signal=('missing' if not slip or not match else 'differs' if slip!=match else 'agrees')
    peers=sum(values=={slip} for values in others.values()) if slip else 0
    return dict(peers=peers,choice=pick,reason=old['after']['reason'],origins=len(set().union(*old['proof'].values())),
                sources=old['proof'],pairs=g['pairs'],copy=g['action']=='review',
                raw=bool(slip and any(c['desk']!=slip for c in related)),card=match,signal=signal,
                ignored=len(related)-sum(all(e[k]==v for k,v in work.items()) for e in related),
                listed=case['listed'])

def predict(cases):
    decisions={cid:inspect(case) for cid,case in cases.items()}
    eligible=[i for i,x in decisions.items() if x['choice'] is not None]
    def order(key):return sorted(eligible,key=lambda i:key(decisions[i]))
    queues=dict(arrival=eligible,copy=order(lambda x:not x['copy']),
                thin=order(lambda x:x['origins']),any=order(lambda x:not x['raw']),
                scoped=order(lambda x:x['signal']!='differs'),listed=order(lambda x:not x['listed']),
                desk=order(lambda x:(x['signal']!='differs',not x['listed'])),
                contrast=order(lambda x:(x['signal']!='differs',not x['listed'],
                                         not (x['signal']=='differs' and x['peers']>0))))
    assert tuple(queues)==METHODS
    return {'decisions':decisions,'queues':queues}
