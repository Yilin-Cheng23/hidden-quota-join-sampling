"""Python 3.11. Inputs are official SNAP .txt.gz files, never rewritten by this script.
Run: python -I -B replay.py DIR [--bench REPEATS]
"""
import collections as co, gzip, hashlib, json, random, sys, runpy, time, tracemalloc, gc
from statistics import median
from pathlib import Path
from math import comb
from fractions import Fraction
from itertools import combinations
assert __debug__
g=runpy.run_path(str(Path(__file__).with_name('grants.py')))
FILES={'CollegeMsg':'50ae2d98ed3bad9ddb18dbd495a89e5e10cfb8f7e86932827db29fc41b41f9fa',
'email-Eu-core-temporal':'f6cc93249978e59d1aba111b55ea10ec553917419a3be1210012b5db3580efa6'}
def read(p,sha):
 raw=p.read_bytes()
 assert hashlib.sha256(raw).hexdigest()==sha
 rows=[tuple(map(int,l.split())) for l in gzip.decompress(raw).splitlines() if l.strip()]
 degree=co.Counter()
 for a,b in set((a,b) for a,b,_ in rows):degree[a]+=1;degree[b]+=1
 pivots=sorted(degree,key=lambda v:(-degree[v],v))[:3]
 seen={}
 for a,b,_ in sorted(rows,key=lambda r:r[2]):
  if b in pivots:seen[(0,pivots.index(b),a)]=None
  if a in pivots:seen[(1,pivots.index(a),b)]=None
 return list(seen),len(rows),pivots

class Explicit:
 def __init__(self):
  self.groups=[[[] for j in range(3)] for s in range(2)]
  self.array=[];self.hits={};self.hist=[0]*4
 def add(self,s,i,z):
  self.groups[s][i].append(z)
  for a in self.groups[1-s][i]:
   e=(a,z) if s else (z,a)
   h=self.hits.get(e,0)
   if not h:self.array.append(e)
   else:self.hist[h]-=1
   self.hist[h+1]+=1; self.hits[e]=h+1
 def draw(self,rng):
  return rng.sample(self.array,min(2,len(self.array)))

class Masks:
 def __init__(self):
  self.m=[{},{}];self.bucket=[[[] for j in range(8)] for s in range(2)]
 def add(self,s,i,z):
  m=self.m[s];b=self.bucket[s];u,j=m.get(z,(0,0))
  if u:
   last=b[u].pop()
   if last!=z:b[u][j]=last;m[last]=u,j
  v=u|(1<<i);assert v!=u
  m[z]=v,len(b[v]); b[v].append(z)
 def rects(self):
  return [(a,b,len(a)*len(b)) for u,a in enumerate(self.bucket[0]) if a
          for v,b in enumerate(self.bucket[1]) if b and u&v]
 @staticmethod
 def select(R,x):
  for a,b,c in R:
   if x<c:return (a[x//len(b)],b[x%len(b)])
   x-=c
  raise AssertionError
 def draw(self,rng):
  R=self.rects();n=sum(x[2] for x in R)
  return [self.select(R,i) for i in rng.sample(range(n),min(2,n))]

class Paths:
 def __init__(self):self.g=[[[] for i in range(3)] for s in range(2)]
 def add(self,s,i,z):self.g[s][i].append(z)
 def draw(self,rng):
  R=[(a,b,len(a)*len(b)) for a,b in zip(*self.g) if a and b]
  if not R:return []
  if max(t[2] for t in R)==1:
   v=list(dict.fromkeys((a[0],b[0]) for a,b,_ in R))
   if len(v)<2:return v
  n=sum(t[2] for t in R)
  while True:
   a,b=[Masks.select(R,i) for i in rng.sample(range(n),2)]
   if a!=b:return [a,b]

def checkdist(h):
 n=sum(h)
 if n<2:return Fraction(),0
 # A redraw of both paths on a projected collision has weights i*j.
 M=sum(i*c for i,c in enumerate(h));D=(M*M-sum(i*i*c for i,c in enumerate(h)))//2
 s=0;err=Fraction();bad=0
 for i in range(1,4):
  for j in range(i,4):
   count=comb(h[i],2) if i==j else h[i]*h[j]
   if count:
    s+=count*i*j
    gap=abs(Fraction(i*j*comb(n,2),D)-1);err=max(err,gap)
    bad+=count*(gap>Fraction(3,4))
 assert s==D
 return err,bad

class Backup:
 # Archive on a grant. Keep ordered two-item and two independent one-item
 # reservoirs for the rest, plus a head of four per list, as in Section 6.
 def __init__(self):
  self.A=[[]for _ in range(6)];self.H=[[]for _ in range(6)]
  self.b=[0]*6;self.two=[[]for _ in range(6)];self.one=[[None]*2 for _ in range(6)]
 def add(self,s,i,z,granted,R):
  j=3*s+i
  if len(self.H[j])<4:self.H[j].append(z)
  if granted:self.A[j].append(z);return
  self.b[j]+=1;n=self.b[j];r=R.randrange(n)
  if n<=2:self.two[j].insert(r,z)
  elif r<2:self.two[j][r]=z
  for i in range(2):
   if R.randrange(n)==0:self.one[j][i]=z
 def size(self,j):return self.b[j]+len(self.A[j])
 def draw(self,R):
  G,j=max((self.size(j)*self.size(j+3),j) for j in range(3))
  if G<4:
   a=list(dict.fromkeys((x,y) for i in range(3) for x in self.H[i] for y in self.H[i+3]))
   return R.sample(a,min(len(a),2))
  def axis(t,disjoint):
   a=self.A[t];n=self.size(t);k=0;out=[]
   ranks=R.sample(range(n),2) if disjoint else [R.randrange(n),R.randrange(n)]
   for i,r in enumerate(ranks):
    if r<len(a):out.append(a[r])
    elif disjoint:out.append(self.two[t][k]);k+=1
    else:out.append(self.one[t][i])
   return out
  u=self.size(j)>=2
  return list(zip(axis(j,u),axis(j+3,not u)))

def quotas():
 def step(a,b,c):return lambda t:a if t<b else c
 # Beyond the last test epoch, all go to the clip. All inequalities checked.
 def tail(q):return lambda t:q(t) if t<8192 else 1<<32
 return {'nested':[tail(step(3,t,128)) for t in (10,129,513,2049)],
         'cross':[tail(step(a,b,c)) for a,b,c in ((2,33,6),(3,130,12),(4,513,24),(5,2049,48))]}
class Service:
 # Stateful streaming implementation. No diagnostic trace is kept during timing.
 def __init__(self,qs,i,policy):
  self.q=qs;self.truth=i;self.live=list(range(len(qs)));self.mode=policy
  self.bound=2;self.target=self.held=1;self.busy=False;self.scale=1;self.t=0
  self.no=self.calls=self.sim=0
 def update(self):
  self.t+=1;t=self.t
  if t==self.bound:
   if t>2 and self.held==self.target:self.scale*=2
   self.bound*=4;self.busy=t<1<<63;self.target=2*self.scale
  if not self.busy:return False
  p=self.held+1
  if self.mode=='filter':
   yes=[i for i in self.live if self.q[i](t)>=p]
   send=bool(yes);self.calls+=len(self.live)
  elif self.mode=='oracle':
   send=self.q[self.truth](t)>=p; self.calls+=1
  elif self.mode=='min':
   send=min(q(t) for q in self.q)>=p;self.calls+=len(self.q)
  else:send=True
  if not send:
   self.sim+=1;self.busy=False;return False
  ok=self.q[self.truth](t)>=p
  if self.mode=='filter':self.live=yes if ok else [i for i in self.live if i not in yes]
  if ok:self.held+=1
  else:self.no+=1
  self.busy=ok and self.held<self.target
  return ok

def timed_backup(facts,reps):
 runs=[]
 for fam,qs in quotas().items():
  for i in range(len(qs)):
   for m in ['bare','filter','min','oracle']:runs.append((fam,i,m))
 def run(row,seed):
  fam,i,m=row;service=Service(Q[fam],i,m);a=Backup();rng=random.Random(seed)
  for f in facts:
   a.add(*f,service.update(),rng);a.draw(rng)
  return service,a
 Q=quotas()
 def sweep(seed,order):
  samples=co.defaultdict(int)
  for row in order:
   t=time.perf_counter_ns();st=run(row,seed);elapsed=time.perf_counter_ns()-t
   samples[row[2]]+=elapsed
   del st
  return samples
 sweep(436,runs)
 times=co.defaultdict(list);peaks=co.Counter()
 for j in range(reps):
  order=list(runs);random.Random(101+j).shuffle(order)
  gc.collect()
  for m,val in sweep(501+j,order).items():times[m].append(val)
 for row in runs:
  gc.collect();tracemalloc.start();st=run(row,501);peak=tracemalloc.get_traced_memory()[1];tracemalloc.stop()
  peaks[row[2]]=max(peaks[row[2]],peak);del st
 return {m:{'ns_all_truths':v,'median_us_per_fact':round(median(v)/(8*len(facts)*1000),3),'max_peak_traced_bytes':peaks[m]} for m,v in times.items()}

def policies(facts):
 out={};n=len(facts)
 for family,qs in quotas().items():
  bottom=lambda t:min(q(t) for q in qs)
  assert all(g['test_A'](64,q) for q in qs+[bottom])
  # A request forced to fail by the chosen virtual schedule is never sent.
  fl=g['run'](64,[bottom],0,n,'filter')
  for i in range(len(qs)):
   b,f=g['compare'](64,qs,i,n);o=g['run'](64,[qs[i]],0,n,'filter')
   assert all(qs[i](t)>=p for p,t in enumerate(fl[1],2))
   assert b[1]==o[1] and not o[2] and not fl[2]
   data={};targets={}
   for name,run in [('bare',b),('filter',f),('min',fl),('oracle',o)]:
    _,yes,no,supp,flip,calls=run
    service=Service(qs,i,name);A=Backup(); R=random.Random(437); H=hashlib.sha256(); grants=set(yes);legal=Masks()
    for t,(s,j,z) in enumerate(facts,1):
     granted=service.update();assert granted==(t in grants)
     legal.add(s,j,z);A.add(s,j,z,granted,R); d=A.draw(R)
     assert len(set(d))==len(d)==min(2,sum(c for a,b,c in legal.rects()))
     for x,y in d: assert legal.m[0][x][0]&legal.m[1][y][0]
     H.update(str(d).encode())
    assert sum(map(len,A.A))==len(yes)
    targets[name]=H.digest()
    data[name]=[len(yes),len(no),len(flip),len(supp),calls*(len(qs) if name=='min' else 1)]
    assert [service.held-1,service.no,service.sim,service.calls]==[data[name][j] for j in (0,1,3,4)]
   assert targets['bare']==targets['filter']==targets['oracle']
   out[family+str(i)]=data
 return out

def benchmark(facts,reps):
 def run(cls,seed):
  r=random.Random(seed);state=cls()
  for f in facts:state.add(*f); state.draw(r)
  return state
 classes=[Explicit,Masks,Paths]
 for c in classes:run(c,66)
 result={};times={c:[] for c in classes}
 for i in range(reps):
  for c in classes[i%3:]+classes[:i%3]:
   gc.collect()
   s=time.perf_counter_ns(); x=run(c,501+i); elapsed=time.perf_counter_ns()-s
   times[c].append(elapsed); del x
 for c in classes:
  gc.collect();tracemalloc.start();x=run(c,501);alloc=tracemalloc.get_traced_memory()[1];tracemalloc.stop()
  result[c.__name__]={'nanoseconds':times[c],'median_us_per_fact':round(median(times[c])/len(facts)/1000,3),'peak_traced_bytes':alloc}
 return result
def replay(facts):
 E=Explicit();M=Masks();P=Paths();rs=[random.Random(10+j) for j in range(3)]
 cnt=0;eligible=0;total_bad=0; worst=Fraction();first=0;early=0
 for t,f in enumerate(facts,1):
  for j,state in enumerate((E,M,P)):state.add(*f)
  n=len(E.array); h=[0]*4
  for a,A in enumerate(M.bucket[0]):
   for b,B in enumerate(M.bucket[1]):
    if a&b:h[(a&b).bit_count()]+=len(A)*len(B)
  assert E.hist==h and n==sum(h)
  for j,state in enumerate((E,M,P)):
   d=state.draw(rs[j]);assert len(set(d))==len(d)==min(2,n) and all(x in E.hits for x in d)
  if n<=30:
   early+=1
   assert {M.select(M.rects(),i) for i in range(n)}==set(E.hits)
   if n>=2:
    p=[u for u,m in E.hits.items() for _ in range(m)]
    H=co.Counter(tuple(sorted((a,b))) for a,b in combinations(p,2) if a!=b)
    assert all(H[tuple(sorted((x,y)))]==E.hits[x]*E.hits[y] for x,y in combinations(E.array,2))
  if n>=2:
   eligible+=1;err,bad=checkdist(h)
   if bad:cnt+=1;first=first or t
   total_bad+=bad;worst=max(err,worst)
 return dict(facts=len(facts),n=n,hist=h[1:],eligible=eligible,fail=cnt,first=first,
             worst=str(worst),last_error=str(err),last_bad=bad,small_checks=early,
             last_pairs=comb(n,2),sum_bad_across_prefixes=total_bad)
if __name__=='__main__':
 for name,sha in FILES.items():
  facts,rows,ids=read(Path(sys.argv[1])/(name+'.txt.gz'),sha)
  if '--bench' in sys.argv:report=dict(index=benchmark(facts,int(sys.argv[-1])),backup=timed_backup(facts,int(sys.argv[-1])))
  else:report=dict(events=rows,hubs=ids,results=replay(facts),alloc=policies(facts))
  print(name,json.dumps(report,sort_keys=True),flush=True)
