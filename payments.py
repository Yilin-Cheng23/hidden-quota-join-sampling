"""Arithmetic control for the separated example, not a sampler.
The tiny independent bucket and coin exercises use exact rational toy laws.
The cutoff g0 and physical feasibility at small widths are not tested.
"""
from fractions import Fraction as F
from itertools import product
assert __debug__

def example(b,s):
    L=8*b+1
    g=12*b; j=2*g; p=j+4; i=j-b; E=i-s
    m=1<<g
    M=48*m*m; n=M-8; N=n*(n-1)
    assert (8*(1+m+m*m)-1).bit_length()==p
    # At an epoch boundary the service is constant long enough to
    # finish a permitted doubling. No simulation of 2^w time steps.
    offer=[min(x//2,b-1) if x<=E else b for x in range(p+2)]
    even=[0]*(p+2)
    real=[0]*(p+2)
    for x in range(2,p+2):
        even[x]=even[x-1] if x%2 else min(even[x-2]+1,offer[x])
        if not x%2:real[x]=real[x-1]
        else:
            u=real[x-1]
            assert (1<<u)<(1<<(x-2))
            real[x]=u
        if x>=4 and x%2==0:real[x]=real[x-2]+int(offer[x-2]>real[x-2])
    assert real[2:]==even[:-2]
    # Insert 0 just after 2^(E-1), 1 and both files just after 2^i.
    assert (1<<i)+2<=4*m*m
    for mode,u in [('ideal',even),('held',real)]:
        def home(t):
            x=(t-1).bit_length()
            return max(z for z in range(x,p+1) if u[z]==u[x])
        e=home((1<<(E-1))+1)
        assert all(home((1<<(E-1))+k)==e for k in (1,2,3))
        assert all(home((1<<i)+k)==p for k in range(1,10))
        B=lambda x:min(u[x],g//2)
        I=lambda x:x-B(x)
        assert I(j)==i
        r=next((x for x in range(j+1) if I(x)>e),None)
        if r is not None:assert I(r-1)==e and B(r)==B(r-1)
        h=I(e)
        deleted={32}
        if r is not None and p>=r:deleted.update((31,33))
        if e>=i:deleted.update((12,21))
        # The other child choices give the same count for this target.
        assert all(sum(child not in pair for pair in product(range(1,4),repeat=2))==4 for child in (1,2,3))
        q=9-len(deleted)
        assert q==6 and e==E+(2 if mode=='held' else 0)
        assert (r is None)==(mode=='held' and s==2)
        print(b,s,mode,'e,h,r,deleted',e,h,r,sorted(deleted))
        if mode!='held':continue
        price12=(max(2,g+2-B(i)-L),2*g+2-B(j),g+2-B(j),g+2-B(j))
        assert sum(price12)==48*b+(7 if s==4 else 8)
        print('public 12',price12,sum(price12))
        assert 3*B(j)+B(i)+L==j//2+int(s==4)
        print("discount surplus at j",3*B(j)+B(i)+L-j//2)
        if s==4:
            Xe=max(0,e-B(e),2+(g+2**30-1)//2**30,min(e,g+2)+(g+2**30-1)//2**30)
            price32=(Xe,max(2,g+2-B(h)-L),g+2-B(e),g+2-B(e))
            price31=(Xe,max(2,g+2-B(r)-L),2,2*g+2-B(r))
            price33=price31[:2]+price31[2:][::-1]
            assert sum(price31)==sum(price33)==2*p-4
            assert sum(price32)==47*b+7 and I(r)==e+1
            assert 9-len(deleted-{31,33})==8
            print('32,31,33',price32,price31,price33)
        eta=F(1,m); Kc=14*14800*(1024+1)
        assert (1-Kc*eta)*q+Kc*eta*4==6-2*Kc*eta
        assert 1-1024*eta<=F(N,M*M)<=1

def toy():
    # Four independent coordinate order tests. On each coordinate two
    # tests of the same mark are nested, not independent.
    n=sum(all(x<2 and x<1 for x in marks) for marks in product(range(4),repeat=4))
    assert F(n,4**4)==F(1,4**4)!=F(1,8**4)
    p=F(3,4)**3
    assert p*F(64,27)==1 and F(64,27)<=4
    # Three independent other buckets, no target in the list.
    a=sum(0 not in row for row in product(range(32),repeat=3))
    z=F(a,32**3)
    assert z==F(31,32)**3 and z*F(32,31)**3==1 and F(32,31)**3<2
    print('toy gates,primary success,absence success',F(n,4**4),p,z)
    coeff=F(1,7); loss=F(1,8)
    print('toy route without failure,positive lost,veto missed',coeff,coeff*(1-loss),coeff*loss)
    # Use the real entry coefficient in a finite set of scalar margin checks.
    C=1024;c=14800*(C+1)
    cases=0
    for j0,g in product((2,3,9),(40,96)):
        eta=F(1,2**g); x=c*eta
        assert 14*x<=F(1,1000)
        p0=F(1,j0); lam=(1+x)/4; alpha=lam/(1-(1-p0)**j0)
        for z,avg in product((1-C*eta,1),(1-eta,F(1),1+(C+1)*eta)):
            p=z*avg/j0
            S=alpha*sum((1-p)**i for i in range(j0))
            rest=(1-alpha)+alpha*(1-p)**j0
            assert p*S+rest==1 and (1-alpha)>0 and alpha*(1-p)**j0>0
            scale=z*S/j0
            assert min(z,1/avg)<=scale/lam<=max(z,1/avg)
            assert scale*(1-eta)>=F(1,4)+x/8
            assert scale*(7*(1-4*x)+eta)+rest*36*C*eta<=F(7,4)-x/8
            assert scale*(1+eta)+rest*(F(6,5)+36*C*eta)<=F(7,4)-x/8
            cases+=1
    print('seven-count rational margin control cases',cases)

if __name__=='__main__':
    for s in (4,2):example(65,s)
    toy()
