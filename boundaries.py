"""Check integer supplies, normalized subdisplay laws and formal powers."""
from itertools import combinations, product
from math import comb
from fractions import Fraction as F
from pathlib import Path
import runpy
assert __debug__
def projection():
 count=0
 for n in range(2,11):
  for k in range(2,13):
   a=min(k,n); sets=list(combinations(range(n),a))
   for r in range(2,min(6,a)+1):
    v={p:F() for p in combinations(range(n),r)}
    for j,s in enumerate(sets):
     wt=4+3*((j==0)-(j==len(sets)-1))
     for p in combinations(s,r):v[p]+=F(wt,4*len(sets)*comb(a,r))
    assert sum(v.values())==1 and max(abs(m*comb(n,r)-1) for m in v.values())<=F(3,4)
    assert comb(n-r,a-r)*comb(n,r)==comb(n,a)*comb(a,r)
    count+=1
 print('subset projections',count)
def deficit(b,w):
 W=w+8; L=(W-1).bit_length()
 return max(z+1-(W**2//(W-z)**2).bit_length()-6*h-2*b[z-h]-2*L for z,h in enumerate(b))
def floors():
 f=runpy.run_path(str(Path(__file__).with_name('catalogue_standalone.py')))
 for w in (40960,40992,81920,122880,122881):
  stages,offers=f['curves'](w,2,w)
  a,height,x,y,_=stages[0]
  u,v=[[q[max(0,z-z%2-2)] for z in range(w+1)] for q in offers]
  assert u[y]<=a and v[x]<=x-y and max(abs(i-j) for i,j in zip(u,v))<=height
  bottom=list(map(min,u,v))
  vals=[deficit(b,w) for b in [u,v,bottom]]
  assert max(vals[:2])<=25 and 2*height-1<=vals[-1]<=max(vals[:2])+2*height
  print('w,h,x,y,integer deficits(low,alt,floor),levels x,y',w,height,x,y,vals,[(b[x],b[y]) for b in (u,v,bottom)])
 w=12; seq=[()]
 for i in range(w+1):
  seq=[p+(x,) for p in seq for x in range(p[-1] if p else 0,i//2+1)]
 d={b:deficit(b,w) for b in seq}
 count=0; badlocal=0
 for b in seq:
  for j in range(1,w+1):
   t=b[:j]+(b[j]+1,)+b[j+1:]
   if t not in d:continue
   count+=1
   assert d[t]<=d[b]
   badlocal+=6*t[j]+2*t[j-t[j]]<6*b[j]+2*b[j-b[j]]
 print('width, sequences, unit lifts, adverse local changes',w,len(seq),count,badlocal)
 for w in (96,255,256,511,512,1024,2048,4097):
  W=w+8; L=(W-1).bit_length(); a=(w-4*L+7)//8
  b=[max(0,min((z-1)//2,a)) for z in range(w+1)]
  assert deficit(b,w)<=32
  P=1<<(2*(w//2)-8); R=1<<(w//2-4); B=1<<(L//2)
  T=R*B; S=R//B; V=1<<(w-5)
  assert P==T*S and V>=8*P and min(V//T,V//S)**3>=1<<W
  assert 4*P+2*(T+S)+5<=1<<w and 12*(P+1)+1<=1<<w and 12*V+1<=1<<w
def charges():
 # Components are formal exponents of U,W, with B bits U^(1/8) W^(1/2).
 def add(a,b):return tuple(x+y for x,y in zip(a,b))
 def sub(a,b):return tuple(x-y for x,y in zip(a,b))
 P=(1,0); T=(F(1,2),F(1,2)); S=(F(1,2),-F(1,2)); one=(0,0)
 B=(F(1,8),F(1,2))
 def row(i,mid):
  sides=({3:P,2:T,1:one},{1:P,2:S,3:one}) if mid else ({3:P,1:one},{1:P,3:one})
  def lock(v):
   return one if v==one else sub(sub(B,v),one if v==P else (0,1))
  winners=[]; marked=[]
  for side in sides:
   order=list(side); winners.append(set(order[order.index(i):]))
  assert winners[0]&winners[1]=={i}
  for n,side in enumerate(sides):
   for j in list(side)[:list(side).index(i)]:
    marked.append(add(P,add(sub(B,side[j]),lock(sides[1-n][i]))))
  return add(P,add(*[lock(s[i]) for s in sides])),marked
 def expand(src,mid=True):
  out=[]
  for word in src:
   rows=[row(int(i),mid) for i in word]
   for j,(_,marks) in enumerate(rows):
    for val in marks:
     for i,(other,_) in enumerate(rows):
      if i!=j:val=add(val,other)
     out.append(val)
  return out
 a=expand('11 12 13 21 22 31 33'.split()); b=expand(['23','32'])
 assert len(a)==28 and max(a)==(0,-F(1,2)) and max(b)==(0,F(1,2))
 print('seven sources, worst U,W powers',len(a),*[str(x) for x in max(a)])
 print('excluded 23/32, worst U,W powers',*[str(x) for x in max(b)])
 for r in range(2,7):
  v=expand(list(product('13',repeat=r)),False)
  assert len(v)==r*2**r and max(v)[0]<0
  print('binary',r,len(v),str(F(2**r-1,2**r+1)),*[str(x) for x in max(v)])
 assert max(expand(list(product('13',repeat=7)),False))==(0,4)
 print('r=7 excluded: bound fails to vanish at this budget')
if __name__=='__main__':projection();charges();floors()
