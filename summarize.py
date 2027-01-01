from pathlib import Path
from statistics import median
import json
assert __debug__
def load(f):
 return {s.split()[0]:json.loads(s.split(' ',1)[1])for s in Path(__file__).with_name(f).read_text().splitlines()}
timing=load('measurements.txt')
for ds,row in load('replay.expected').items():
 r=row['results']; t=timing[ds]
 print(ds,r['n'],r['fail'],r['eligible'],round(100*r['last_bad']/r['last_pairs'],2))
 for key in ('bare','filter','min','oracle'):
  print(key,[sum(z[key][i] for z in row['alloc'].values()) for i in range(5)])
 for group,n,x,k in [('backup',8,'ns_all_truths','max_peak_traced_bytes'),('index',1,'nanoseconds','peak_traced_bytes')]:
  for key,m in t[group].items():
   v=round(median(m[x])/(n*r['facts']*1000),3)
   assert len(m[x])==9 and v==m['median_us_per_fact']
   print(key,v,m[k])
 print("filter faster",sum(a<b for a,b in zip(t['backup']['filter']['ns_all_truths'],t['backup']['bare']['ns_all_truths'])))
