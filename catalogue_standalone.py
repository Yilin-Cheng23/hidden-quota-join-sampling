"""Allocation and supply arithmetic only. Integer stress widths are not data traces.
Outputs on the designated low supply count physical refusal times, internal
suppressions, indicators of separation by the respective stage end, and the
maximum physical count across possible actual supplies. No empirical claim
about all policies, no witness retrieval, no display sampling or throughput.
"""
from math import isqrt
assert __debug__

def geometry(w,hcap):
    W=w+8;L=(W-1).bit_length()
    p=w//32;J=p//320
    steps=[min(hcap,5*(J//(i+1)).bit_length()) for i in range(J)]
    S=sum(steps);assert S<=p//32
    a=p; ends=0
    b=[min(p,z//2) for z in range(w+1)]
    caps=[]
    for i,h in enumerate(steps):
        x=6*(a+S)+2*(a+h)+2*L;y=x-a-S
        assert x<w//3 and y<8*p+2*L and x-2*h>=8*p+2*L
        assert x%2==0 and y>2*h
        assert ends<(1<<(y-2*h))
        ends+=(1<<(y-8))+(1<<(x//2-4))
        assert 1<<(y-2*h)<=ends<=1<<(y-1)
        caps.append((a,h,x,y,ends))
        a+=h
    for i,(a,h,x,y,_) in enumerate(caps):
        prev=caps[i-1][3] if i else y-2*h
        assert prev<=y-2*h
        for z in range(prev+1,y+1):b[z]=a
        prev=caps[i-1][2] if i else caps[-1][3]
        assert prev<=x-2*h
        for z in range(prev+1,x+1):b[z]=a+S
    for z in range(caps[-1][2]+1,w+1):b[z]=(w-4*L)//8
    return caps,b,[(z-((W**2//(W-z)**2).bit_length()-1)-2*L) for z in range(w+1)]

def smooth(b):
    w=len(b)-1
    c=[0]*(w+1)
    for z in range(2,w+1,2):
        c[z]=min(c[z-2]+1,b[z])
        if z<w:c[z+1]=c[z]
    return c

def raw(base,caps,bits):
    b=base[:]
    for v,(a,h,x,y,_) in zip(bits,caps):
        end=y if v else x
        for i in range(end-2*h+1,end+1):b[i]+=h
    return b

def quota(c,t):
    if t==1:return 1
    z=t.bit_length()//2*2
    z=min(z,(len(c)-1)//2*2)
    old=c[z-2]
    if c[z]==old:return 1<<old
    return isqrt((t<<(2*old))>>(z-1))

def curves(w,limit,cap):
    epochs,base,z=geometry(w,cap)
    k=min(limit-1,len(epochs)-1)
    order=[smooth(raw(base,epochs,[int(i==j) for i in range(len(epochs))])) for j in range(-1,k)]
    return epochs,order

def count(w,offers,truth,cut):
    # At tau=2^(2i-1), quota=2^c[2i-2]. On this family a requested
    # doubling either fails on the first request or finishes in the epoch.
    candidates=set(range(len(offers)))
    u=0; refused=[]; suppressed=0; completed=0
    for j in range(2,2*(w//2),2):
        if 1<<(j-1)>cut:break
        will={i for i in candidates if offers[i][j-2]>=u+1}
        if truth in will:
            candidates=will
            assert (1<<u)<=3*(1<<(j-1))
            if (1<<(j-1))+(1<<u)-1<=cut: completed+=1
            u+=1
        else:
            if not will:suppressed+=1
            else:
                refused.append((j-1,tuple(sorted(will))))
                candidates-=will
        assert truth in candidates
    assert len(refused)<len(offers)
    return refused,suppressed,completed

def test(w,m,H):
    epochs,o=curves(w,m,H)
    k=len(o)-1
    # Full user prefix has no right-hand input. Last stage excluded as a witness.
    latest=epochs[-1][-1]
    data=[count(w,o,t,latest) for t in range(k+1)]
    for t,offer in enumerate(o):
        _,_,baseline=count(w,[offer],0,latest)
        assert data[t][2]==baseline
    refusal=data[0][0]
    for time,indices in refusal:
        assert 1<<time<latest
        for i in indices:
            a,h,x,y,end=epochs[i-1]
            # May also distinguish during the lag *after* end. Check separately.
            assert time>=y-2*h
    witnessed=[]
    for i,(a,h,x,y,end) in enumerate(epochs[:k]):
        witnessed.append(int(any(i+1 in ids and 1<<t<=end for t,ids in refusal)))
    print("width,list,cap",w,k+1,H,"low refusal/suppression",len(refusal),data[0][1],
          "before own end",witnessed,"maximum",max(len(r) for r,_,_ in data))
    if k==0:assert not refusal
    if k==1 and H>=15:assert len(refusal)==1

if __name__=="__main__":
    for m in [1,2,4,8,12]:test(122880,m,20)
    test(40960,4,5)

def check_supply(w):
    # Set the cap so that none of the logarithmic heights is truncated.
    W=w+8; L=(W-1).bit_length()
    stages,f,_=geometry(w,5*w.bit_length())
    J=len(stages)
    assert J>=2
    low=None
    peaks=[-10**6]*3
    probes=0
    # ceil(log_2((W-i)^2 2^i / W^2)) - 2L by integer division.
    Z=[i+1-((W*W)//((W-i)**2)).bit_length()-2*L for i in range(w+1)]
    for pivot in range(-1,J-1):
        bits=[int(j==pivot) for j in range(J)]
        b=raw(f,stages,bits)
        assert all(0<=e<=i//2 and (not i or b[i-1]<=e) for i,e in enumerate(b))
        c=smooth(b)
        hmin=w+1
        for i,e in enumerate(c):
            if not i%2:hmin=min(hmin,b[i]-i//2)
            assert e==hmin+i//2
        lag=[c[max(0,i-i%2-2)] for i in range(w+1)]
        assert lag[-1]==(w-4*L)//8
        for r,seq in enumerate([b,c,lag]):
            defect=max(Z[i]-6*e-2*seq[i-e] for i,e in enumerate(seq))
            peaks[r]=max(peaks[r],defect)
            assert defect<=[16,17,25][r]
        if pivot==-1:low=c
        else:
            a,h,x,y,v=stages[pivot]
            assert low[:y-2*h+1]==c[:y-2*h+1]
            assert all(c[i]>=low[i] for i in range(y+1))
            assert v<stages[-1][-1]
        prev=0
        for j,(a,h,x,y,v) in enumerate(stages):
            D=1<<(x-y); P=1<<(x-8); R=isqrt(P); Q=P//D
            start=1<<(y-2*h)
            assert R*R==P and R==(1<<(L-4+a+h))*D**3 and Q==(1<<(y-8))
            assert prev<start<=prev+Q<prev+Q+R==v<=4*Q<=1<<(y-1)
            assert v+1+3*(P+R+1)+1<=1<<(x-1)
            assert quota(c,start-1)<=1<<a
            assert quota(c,v)<=1<<(a+h*bits[j])
            assert quota(c,1<<(x-1))<=D or not bits[j]
            for t in (start-1,start,prev+Q,v,1<<(y-1),1<<(x-1),1<<w):
                q=quota(c,t)
                z=min(t.bit_length()//2*2,w//2*2)
                h0=c[z-2]; step=c[z]-h0
                # Independent squared inequalities for floor(C) and floor(W*C)/W.
                denom=1<<(z-1) if step else 1
                numer=(t if step else 1)<<(2*h0)
                assert q*q*denom<=numer<(q+1)**2*denom
                assert isqrt(W*W*numer//denom)//W==q
                assert q.bit_length()-1==lag[min(w,t.bit_length())]
                if t<1<<w:assert q<=quota(c,t+1)<=q+1
                probes+=1
            prev=v
    print('supply width,list,max ceil defects(raw,minorant,quota),integer probes',w,J,peaks,probes)

if __name__=='__main__':
    for width in (40960,40961,122880):check_supply(width)

