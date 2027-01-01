from pathlib import Path
import re,json
s=Path(__file__).with_name("boundaries.expected").read_text().split('integer deficits(low,alt,floor),levels x,y 122880 ')[1].splitlines()[0]
h,x,y,def1,def2,bott,a,b,c,d,e,f=map(int,re.findall('[0-9]+',s))
assert (e,f)==(c,b) and x-y==c
import sys
if __name__=='__main__':
 t=sys.stdout
 def val(k,v):print('\\newcommand{\\'+k+'}{'+str(v)+'}',file=t)
 for k,v in zip(['earlyLow','earlyHigh','lateLow','lateHigh','idxEarly','idxLate','needFloor','needLow','needAlt'],[b,d,c,a,y,x,bott,def1,def2]):val(k,v)
 for prefix,line in zip(['col','mail'],Path(__file__).with_name('replay.expected').read_text().splitlines()):
  r=json.loads(line.split(' ',1)[1])['results']
  for key in ['n','facts','fail','eligible']:val(prefix+key,r[key])
  val(prefix+'bad',f"{100*r['last_bad']/r['last_pairs']:.2f}\\%")
