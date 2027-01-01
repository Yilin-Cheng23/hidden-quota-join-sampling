"""Local exact allocation checks. No witness retrieval or display-time simulation."""
from itertools import combinations, combinations_with_replacement
from fractions import Fraction
assert __debug__

def test_A(w, q):
    W=w+8; L=(W-1).bit_length()
    b=[min(i//2,q(1<<max(i-1,0)).bit_length()-1) for i in range(w+1)]
    return all((W-i)**2 << i <= W*W << (6*h+2*b[i-h]+2*L+32)
               for i,h in enumerate(b))

def run(w, qs, truth, stop, mode):
    # The extended trace is diagnostic output, never supplied to the policy.
    held=1; u=0; target=1; seeking=False
    live=set(range(len(qs)))
    hist=[]; yes=[]; no=[]; flip=[]; virtual=[]; archive=[]; state=[]
    filtering = mode=='filter' and len(qs)<=w
    next_stage=2; last=1<<(2*(w//2)-1)
    calls=0
    for t in range(1,stop+1):
        if t==next_stage:
            if t!=2 and held==target:u+=1
            assert 1<<u <= held < 2<<u
            target=2<<u
            seeking=t<last
            next_stage*=4
        if seeking:
            page=held+1
            if filtering:
                calls+=len(live)
                accepts={i for i in live if qs[i](t)>=page}
            else:accepts=None
            if filtering and not accepts:
                virtual.append(t); got=False; action='internal denial'
            else:
                got=qs[truth](t)>=page
                if got:
                    yes.append(t); action='grant'
                    if filtering:live=accepts
                else:
                    no.append(t); action='denial'
                    if filtering:live-=accepts
                    # Independent Q_flip test against the physical prefix.
                    if t<stop and any(q(t)>=page and all((q(a)>=p)==ok for a,p,ok in hist) for q in qs):
                        flip.append(t)
                hist.append((t,page,got))
            assert truth in live and got==(qs[truth](t)>=page)
            if got:
                held+=1; archive.append(t)
            if not got or held==target:seeking=False
        else:action='idle'
        state.append((u,held,target,seeking,tuple(archive),action,tuple(sorted(live))))
    assert len(yes)==held-1 and len(hist)==len(yes)+len(no)
    assert len(no)<=w//2-1
    if filtering:
        assert len(no)<len(qs)
        assert flip==[j for j in no if j<stop]
        assert calls<=len(qs)*(len(hist)+len(virtual))
    else:assert calls==0
    return state,yes,no,virtual,flip,calls

def compare(w,qs,i,t):
    bare=run(w,qs,i,t,'direct')
    wrap=run(w,qs,i,t,'filter')
    assert bare[1]==wrap[1]
    assert bare[2]==sorted(wrap[2]+wrap[3])
    assert all(b[:5]==c[:5] for b,c in zip(bare[0],wrap[0]))
    return bare,wrap

def small():
    w=64
    qs=[lambda t:3 if t<10 else 1<<(w//2),lambda t:3 if t<33 else 1<<(w//2)]
    assert all(test_A(w,q) for q in qs)
    assert all(qs[1](t)<=qs[0](t) for t in range(1,129))
    print('time quota committed held target still_seeking archive operation survivors')
    for i in range(2):
        bare,wrap=compare(w,qs,i,33)
        for t in (2,8,9,10,32,33):
            print(t,qs[i](t),*wrap[0][t-1])
        print('truth',i,'direct denials',bare[2],'physical denials/internal/flips/evaluations',*wrap[2:])
        assert wrap[3]==[9] and wrap[2]==[32]*i and wrap[4]==[32]*i
        assert wrap[0][7][1]==3 and 8 in wrap[0][7][4] and 9 not in wrap[0][8][4]
        # The common lower schedule can be emulated by suppressing grants and denials
        # of the underlying implementation except for known successful requests.
        low=run(w,[qs[1]],0,33,'filter')
        assert not low[2] and all(qs[i](t)>=page for page,t in enumerate(low[1],2))
    cut=compare(w,qs,1,32)[1]
    assert cut[2]==[32] and not cut[4]
    print('B ending at 32: physical',cut[2],'flippable',cut[4])
    # Nine distinct jumps at a much smaller width. The fallback sees no evaluator.
    fallback=[lambda t,i=i:1 if t<i else 16 for i in range(2,11)]
    assert all(test_A(8,q) for q in fallback)
    assert all(compare(8,fallback,i,33)[1][-1]==0 for i in range(9))
    print('w=8,d=9 fallback: no evaluator calls')
    # Complete small finite grid of schedules on all potential request times.
    times=(2,8,9,32,33,34,35)
    def make(levels):
        table=dict(zip(times,levels))
        q=[1]
        for t in range(1,36):q.append(table.get(t,q[-1]))
        return lambda t:q[min(t,35)]
    grid=[make(v) for v in combinations_with_replacement(range(1,6),len(times))]
    assert all(test_A(8,q) for q in grid)
    count=0
    for pair in combinations(grid,2):
        for i in range(2):
            compare(8,pair,i,35); count+=1
    print('allocation-only w=8 schedules, (pair,truth) checks',len(grid),count)
    # A two-by-two grid. Uniform on the two perfect matching edges in the
    # complete graph of four cells, and uniform on all six edges.
    edges=list(combinations(range(4),2))
    for pairs in [[(0,1),(2,3)],edges]:
        prob=lambda e:Fraction(int(e in pairs),len(pairs))
        marg=[sum(prob(e) for e in edges if v in e) for v in range(4)]
        assert marg==[Fraction(1,2)]*4
        print('pairs',len(pairs),'all marginals',str(marg[0]),'relative errors',*[abs(6*prob(e)-1) for e in edges])
if __name__=='__main__':small()
