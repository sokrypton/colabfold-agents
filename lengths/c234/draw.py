"""Generate the three sets in ob0-fresh-lengths-v1.md. CPU-only. No measurements."""
from collections import defaultdict
import hashlib,io,csv,re,sys,json
from pathlib import Path
def draw(diff,binary,exclude):
 assert all(re.fullmatch(r'[0-9a-f]{64}',s) for s in (diff,binary))
 assert all(type(v) is int and v>0 for v in exclude)
 def h(n):
  return hashlib.sha256(f'ob0-transfer-v1/{diff}/{binary}/{n}'.encode('ascii')).hexdigest()
 left=set(range(200,1401))-set(exclude)
 def take(group,cell,lo,hi):
  cohort=[n for n in range(lo,hi+1) if n in left]
  n=min(cohort,key=lambda k:(h(k),k),default=0)
  if n:left.remove(n)
  return [group,cell,lo,hi,len(cohort),n or '',(n+63)//64 if n else '',(n-1)%64+1 if n else '',h(n)if n else '']
 rows=[take('range',str(v),max(200,v-100),min(1400,v+99)) for v in range(200,1401,200)]
 rows.extend(take('short',f'Q{q}-{k*16+1}-{(k+1)*16}',64*(q-1)+16*k+1,64*(q-1)+16*(k+1))for q in range(7,10)for k in range(4))
 rows.extend(take('longer',f'Q{q}',64*(q-1)+1,64*q)for q in range(11,23))
 assert len(rows)==31 and len({r[5]for r in rows if r[5]})==sum(bool(r[5])for r in rows)
 return rows
def emit(rows):
 f=io.StringIO();w=csv.writer(f,lineterminator='\n')
 w.writerow('panel cell low high eligible tokens tile_count tail rank_digest'.split())
 w.writerows(rows);return f.getvalue().encode('ascii')
def report(frozen):
 x=json.loads(Path(frozen).read_bytes())
 assert set(x)=={'base_commit','source_diff_sha256','executable_sha256','rules','timing','excluded','spec_sha256','frozen_utc'}
 assert re.fullmatch(r'[0-9a-f]{40}',x['base_commit'])
 assert x['rules']and x['timing']and re.fullmatch(r'20[2-9][0-9]-\d\d-\d\dT\d\d:\d\d:\d\dZ',x['frozen_utc'])
 assert x['spec_sha256']=='86087e6f8457c9e1439d4cedbb90cd6472b9b5417c0e00fd9c26c19b481e8361'
 assert all(re.fullmatch(r'[1-9][0-9]*',k) and v for k,v in x['excluded'].items())
 excluded=set(map(int,x['excluded']))
 assert set(range(200,1401,200))|{224,237,333,424,504,567,728,863,912,1079,1152,1183,1343,1392}<=excluded
 return emit(draw(x['source_diff_sha256'],x['executable_sha256'],excluded))
if __name__=='__main__':
 assert len(sys.argv)==2
 sys.stdout.buffer.write(report(sys.argv[1]))
