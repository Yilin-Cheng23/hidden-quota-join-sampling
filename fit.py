"""python -I -B fit.py DATA /path/to/compiled-fit"""
import runpy,sys,random,subprocess
from pathlib import Path
from fractions import Fraction
from collections import Counter
assert __debug__
h=runpy.run_path(str(Path(__file__).with_name('replay.py')))
def oracle(facts,words):
 masks=[{},{}];mat=h['Explicit']();rows=[];sizes=[];n=0
 for (s,i,z),word in zip(facts,words):
  mat.add(s,i,z)
  masks[s][z]=masks[s].get(z,0)|(1<<i)
  sizes.append(sum(map(len,masks)))
  groups=[[[] for j in range(8)] for _ in range(2)]
  for side,m in enumerate(masks):
   for name,b in m.items():groups[side][b].append(name)
  rects=[(l,r,len(l)*len(r))for x,l in enumerate(groups[0])for y,r in enumerate(groups[1])if (x&y) and l and r]
  n=sum(r[2] for r in rects);assert n==len(mat.array)
  if n<2:chosen=list(mat.array)
  else:
   k=word%(n*(n-1));i,j=divmod(k,n-1)
   chosen=[h['Masks'].select(rects,pos) for pos in (i,j+int(j>=i))]
  assert all(x in mat.hits for x in chosen) and len(set(chosen))==min(n,2)
  rows.append(' '.join(map(str,[n]+[v for x in chosen for v in x]+[-1]*(4-2*len(chosen)))))
 return rows,sizes,n
def check(name,facts,cmd):
 rng=random.Random(773)
 words=[rng.getrandbits(64)for _ in facts]
 words[2::13]=[0]*len(words[2::13])
 words[6::13]=[(1<<64)-1]*len(words[6::13])
 oracle_rows,sizes,n=oracle(facts,words)
 assert all(0<=z<4096 for s,i,z in facts)
 print(name,'facts',len(facts),'records',max(sizes),'largest n',n,'rank bound',Fraction(n*(n-1),2**64))
 for cap in [512,256]:
  total=0;bad=Counter();tested=0;peak=0;minima=[];counts=Counter()
  for family,qs in h['quotas']().items():
   for truth in range(4):
    for policy in ['filter','bare','min','oracle']:
     req=h['Service'](qs,truth,policy)
     lines=[f'{cap} {len(facts)}'];first=0;need=0;held=1
     for t,((s,i,z),word,used) in enumerate(zip(facts,words,sizes),1):
      granted=int(req.update());held+=granted
      need=max(need,2*((used+held-1)//held))
      if not first and used*2>cap*held:first=t;partial=held
      lines.append(f'{granted} {s} {i} {z} {word}')
     assert held<=16
     minima.append(need);total+=1
     out=subprocess.run([cmd],input='\n'.join(lines)+'\n',text=True,stdout=subprocess.PIPE,check=True).stdout.splitlines()
     end=out.pop().split()
     assert end[0]=='end'
     if first:
      assert out.pop()==f'overflow {first} {sizes[first-1]-1} {partial}'
      assert int(end[2])==partial
      bad[first]+=1;counts[policy]+=1
     else:
      assert list(map(int,end[1:3]))==[sizes[-1],held]
      peak=max(peak,held*cap)
     assert out==oracle_rows[:first-1 if first else len(facts)]
     tested+=len(out)
     print(cap,family+str(truth),policy,'minimum even bytes',need,'first failure',first,'final records and pages',*end[1:3])
  print('summary',cap,'schedules x policies',total,'complete',total-sum(bad.values()),'checked outputs',tested,'peak granted payload',peak,'worst required',max(minima),'first overflow',sorted(bad.items()),'failures',sorted(counts.items()))
if __name__=='__main__':
 for name,sha in h['FILES'].items():
  check(name,h['read'](Path(sys.argv[1])/(name+'.txt.gz'),sha)[0],str(Path(sys.argv[2]).resolve()))
