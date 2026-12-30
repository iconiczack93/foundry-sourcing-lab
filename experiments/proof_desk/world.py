"""Invented press-release jobs. No decision code or lookup service is loaded."""
from random import Random
SETS = {
    # shared desk among wrong profiles, shift move, card error, missing slip,
    # mirror rate, template rate, archive listing, listed retrieval, unlisted retrieval
    'regular': (.22,.05,.035,.12,.32,.12,.80,.94,.08),
    'syndicated': (.36,.09,.07,.17,.81,.65,.67,.83,.12),
    'swaps': (.83,.30,.10,.22,.54,.32,.57,.66,.20)
}
DESKS=['Iris','Lake','Pine','Rust','Gold','Clay']
DUTIES=['Proof','Layout','Color']
SHIFTS=['AM','PM']

def draw(seed,n):
    rng=Random(seed)
    public,private={},{}
    def take(rate): return rng.random()<rate
    def other(items,x):return rng.choice([i for i in items if i!=x])
    def edits():
        a=[0]*12
        for j in rng.sample(range(12),rng.randint(3,6)): a[j]=rng.randint(1,24)
        return a
    def nums(prefix,n):return [prefix+str(i) for i in rng.sample(range(10000,99999),n)]
    tids=iter(nums('t',n*len(SETS)))
    for group,(near,move,noise,miss,copies,house,index,read,discover) in SETS.items():
        visible,key={},{}
        for cid in nums('c',n):
            job=next(tids)
            duty=rng.choice(DUTIES)
            shift=rng.choice(SHIFTS)
            day='2026-11-%02d'%rng.randint(2,28)
            people=nums('p',3)
            owner,neighbour,stranger=people
            # True assignment, then roster, then publishing. No template or signal equals a label.
            primary=rng.choice(DESKS)
            adjacent=primary if take(near) else other(DESKS,primary)
            roster={owner:primary,neighbour:adjacent,stranger:rng.choice(DESKS)}
            available=people[1:] if take(.055) else people[:]
            rng.shuffle(available)
            # One slip may have been filled before a last-minute reassignment.
            jobdesk=other(DESKS,primary) if take(move) else primary
            def noisy(x):return other(DESKS,x) if take(noise) else x
            slip=None if take(miss/2) else noisy(jobdesk)
            work={'role':duty,'shift':shift,'day':day}
            cards=[]
            for person in available:
                if not take(miss/2):
                    cards.append(dict(work,profile=person,desk=noisy(roster[person])))
                for _ in range(rng.randint(0,2)):
                    extra=dict(work,profile=person,desk=rng.choice(DESKS))
                    field=rng.choice(['role','shift','day'])
                    extra[field]={'day':'2026-11-01','role':other(DUTIES,duty),'shift':other(SHIFTS,shift)}[field]
                    cards.append(extra)
            rng.shuffle(cards)
            listed=take(index)
            found=take(read if listed else discover)
            # A source can import the wrong row. Some independent pages make the same slip.
            syndicated=take(copies)
            misfiled=(owner not in available) or take(.19 if not syndicated else .31)
            choice=neighbour if misfiled else owner
            distinct=rng.randint(1,3) if syndicated else rng.randint(2,5)
            template=take(house)
            frame={j:rng.randint(1,24) for j in rng.sample(range(12),rng.randint(3,5))}
            docs,claims,ctx,roots=[],[],{},{}
            ids=iter(nums('s',48))
            def put(who,marks,origin=None,parent=None,kind=None):
                sid=next(ids)
                docs.append({'id':sid,'parents':[parent] if parent else []})
                claims.append(dict(source=sid,profile=who,subject=job,kind=kind or rng.choice(['card','return']),start=day,end=None))
                ctx[sid]=marks
                roots[sid]=origin or sid
                return sid
            for j in range(distinct):
                linked=choice if j==0 or not take(.075) else other(available,choice)
                raw=edits()
                if template:
                    for i,v in frame.items(): raw[i]=v
                src=put(linked,raw)
                for _ in range(rng.randint(1,3) if syndicated else int(take(.14))):
                    marks=edits() if take(.18) else raw[:]
                    for i in rng.sample(range(12),rng.randint(0,3)):marks[i]=rng.choice([0,None,rng.randint(1,24)])
                    put(linked,marks,src,src if take(.44) else None)
            if take(.035):put(choice,edits(),kind='deny')
            if take(.48):put(rng.choice(available),edits(),kind='mention')
            rng.shuffle(docs);rng.shuffle(claims)
            case=dict(target=job,profiles=[dict(id=p,qualified=True) for p in available],sources=docs,
                      claims=claims,as_of=day)
            visible[cid]=dict(row={'case':case,'context':ctx},work=work,slip=slip,cards=cards,listed=listed)
            key[cid]=dict(signer=owner,receipt=owner if found else None,origins=roots,
                          template=template,shared=syndicated,desk_collision=primary==adjacent)
        public[group]=visible
        private[group]=key
    return public,private
