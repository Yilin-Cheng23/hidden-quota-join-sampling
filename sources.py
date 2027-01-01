"""Enumerate the eight sources of Supplement L and a split-source control.

The parameters are formal units in a product of four estimates. H is a
bounded multiplier on long locks of size P. Its test values need not be
realized by the finite user streams. Use H=1 for the simplified charges.
"""
from fractions import Fraction as F
from itertools import product
from math import prod

assert __debug__
labels=(1,2,3)

def laws(j):
    for v in labels:
        groups=[(1,),(2,),(3,)]
        if v==2 and j==8:groups=[(1,),(2,3)]
        for u in groups:yield (u,(v,))

def cuts(j,A,D,H,W,R,split=False):
    P=R*R
    assert j==8
    short=D
    assert P%short==0 and R>=short*W and 1<=H<=A<=D
    Q=P//short
    # axis metadata for the four corners
    length=(Q,P,P,P)
    pages=(A,D,D,D)
    maxcost=F();marks=set();prods=set();worst=None
    charge=A*D**3*W*H
    for f in laws(9 if split else j):
        forced=[]
        for i,axis in enumerate(length):
            subset=f[i//2]
            forced.append(set(range(max(subset)+1,4) if i%2==0 else range(1,min(subset))))
        # legal witnesses under each conditioning
        valid=tuple(tuple(k for k in labels if all(k not in forced[i] for i in [r,r+1])) for r in [0,2])
        assert valid==f
        for a in product(*valid):
            assert a not in prods
            prods.add(a)
            for i,block in enumerate(forced):
                for miss in sorted(block):
                    marks.add((f,a,i,miss))
                    factors=[]
                    for r,long in enumerate(length):
                        witness=a[r//2]
                        k=miss if r==i else witness
                        sizes={1:1,2:R,3:long} if r%2==0 else {1:long,2:R,3:1}
                        m=sizes[k]
                        if i==r:price=F(pages[r]*W,m)
                        elif m==1:price=F(1)
                        else:
                            if k==2 and len(valid[r//2])>1 and len(forced[r])==0:
                                assert F(W,long)<=F(1,R)
                            price=F(pages[r]*(H if m==P else 1),m)
                        factors.append(price)
                    val=prod(factors)*F(P*P*R,charge)
                    if val>maxcost:
                        maxcost=val;worst=(a,i,miss)
    assert prods==set(product(labels,repeat=2))
    if not split:assert maxcost<=1
    return len(marks),maxcost,worst

if __name__=="__main__":
    j=8
    for A,D,H in [(1,2,1),(16,256,8),(256,256,8),(128,4096,4)]:
        n,r,key=cuts(j,A,D,H,512,2**30)
        _,bad,bkey=cuts(j,A,D,H,512,2**30,True)
        assert n==34
        print("laws",j,"A,D,H",A,D,H,"marks",n,"max",r,key,"split",bad,bkey)
        if j<9 and A==256:assert bad>=32
