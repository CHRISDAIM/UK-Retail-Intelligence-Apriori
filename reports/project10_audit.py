import csv
import hashlib
import json
import math
import statistics
from collections import Counter,defaultdict
from pathlib import Path

ROOT=Path(__file__).resolve().parent
roles=['original','replication','corrected','memray']
E={n:json.loads((ROOT/n/'evidence.json').read_text()) for n in roles}
def key(x):return float(x['fraction']),float(x['support']),int(x['length'])
def k4(x):return (*key(x),x['algorithm'])
alg={'apriori','eclat','fpgrowth'}
assert len({v['source_sha256'] for v in E.values()})==1
paired={}
summaries={}
verification={}
for n in roles[:2]:
 d=E[n]
 assert len(d['rows'])==len({key(x) for x in d['rows']})==60
 got={}
 sig={}
 for cell in d['rows']:
  rs=cell['runs']
  assert len(rs)==15
  assert {(r['algorithm'],r['rep'])for r in rs}=={(a,i) for a in alg for i in range(5)}
  c,dig=tuple({(r['count'],r['digest']) for r in rs}.pop()) if len({(r['count'],r['digest']) for r in rs})==1 else (None,None)
  assert c and len(dig)==64 and cell['threshold']==math.ceil(cell['support']*cell['n'])
  sig[key(cell)]=(c,dig,cell['n'],cell['threshold'])
  for a in alg:
   selected=[r for r in rs if r['algorithm']==a]
   got[(*key(cell),a)]=[statistics.median(r['seconds'] for r in selected),statistics.median(r['peak_rss_kib'] for r in selected),c]
 actual={k4(x):[float(x['median_seconds']),float(x['median_rss']),int(x['count'])] for x in csv.DictReader((ROOT/n/'summary.csv').open())}
 assert actual==got
 summaries[n]=got
 paired[n]=sig
 verification[n]={'cells':len(sig),'runs':sum(len(r['runs'])for r in d['rows']),'csv_rows':len(actual),'rss_distinct_run_values':len({r['peak_rss_kib'] for cell in d['rows'] for r in cell['runs']}),'distinct_runtime_runner':d['environment']}
assert paired['original']==paired['replication'] and E['original']['audit']==E['replication']['audit']
for mode,col in [('rss','delta_rss_bytes'),('python','peak_python_bytes'),('memray','peak_tracked_bytes')]:
 n='memray' if mode=='memray' else 'corrected'
 g=defaultdict(list)
 reps=defaultdict(set)
 seen=set()
 for r in E[n]['rows']:
  if n=='corrected' and r['mode']!=mode:continue
  k=k4(r)
  assert r['algorithm'] in alg and (r['count'],r['digest'])==paired['original'][key(r)][:2]
  assert (k,r.get('rep')) not in seen
  seen.add((k,r.get('rep')))
  reps[k].add(r.get('rep'))
  assert isinstance(r[col],int) and r[col]>=0
  if mode=='rss':
   assert r[col] == r['sampled_peak_rss_bytes']-r['baseline_rss_bytes']
   assert r['samples']>=1 and r['baseline_rss_bytes']>0
  g[k].append(r[col])
 exp=1 if mode=='memray' else 3
 assert len(g)==(24 if mode=='memray' else 180)
 assert all(x==({None} if exp==1 else {0,1,2}) for x in reps.values())
 assert all(sum(k[:3]==c for k in g)==3 for c in {k[:3]for k in g})
 got={k:statistics.median(v)for k,v in g.items()}
 if exp>1:
  actual={k4(r):[float(r[col])for col in ('median','q1','q3')] for r in csv.DictReader((ROOT/n/(mode+'.csv')).open())}
  assert actual=={k:[got[k],*statistics.quantiles(v,n=4,method='inclusive')[::2]]for k,v in g.items()}
 assert len(seen)==len(g)*exp
 verification[mode]={'runs':len(seen),'cells':len(g)//3,'csv_rows':len(g) if exp>1 else None,'zeros':sum(x==0 for v in g.values()for x in v),'min_bytes':min(x for v in g.values()for x in v),'max_bytes':max(x for v in g.values()for x in v)}
 if mode=='rss':
  ss=[r['samples']for r in E[n]['rows']if r['mode']=='rss']
  verification[mode]['samples_min_median_max']=[min(ss),statistics.median(ss),max(ss)]
 summaries[mode]=got
def winners(g,j=None):
 vals=defaultdict(list)
 for k,v in g.items(): vals[k[:3]].append(((v[j] if j is not None else v),k[-1]))
 return {k:'+'.join(sorted(a for v,a in a_v if v==min(a_v)[0])) for k,a_v in vals.items()}
w={n:winners(summaries[n],0 if n in roles[:2] else None)for n in summaries}
stats={n:dict(Counter(v.values())) for n,v in w.items()}
overlaps={}
for a,b in [('original','replication'),('rss','python'),('rss','memray'),('python','memray')]:
 keys=sorted(w[a].keys()&w[b].keys())
 overlaps[a+':'+b]={'agree':sum(w[a][k]==w[b][k] for k in keys),'total':len(keys),'examples':[(k,w[a][k],w[b][k]) for k in keys if w[a][k]!=w[b][k]][:5]}
for n in roles[:2]:stats[n+'-old-rss']=dict(Counter(winners(summaries[n],1).values()))
keys=sorted(w['original'])
def fold(a,b,where):return [summaries[a][(*k,x)][0]/summaries[b][(*k,x)][0] for k in keys for x in where]
def mi(x):return round(x/2**20,3)
sample={}
for k in sorted(w['memray']):
 sample[str(k)]={a:[mi(summaries[m][(*k,a)]) for m in ('rss','python','memray')]for a in sorted(alg)}
controls=dict(E['corrected']['controls']); controls['memray_peak_bytes']=E['memray']['control_peak_bytes']
assert controls['rss']['sampled_peak_rss_bytes']-controls['rss']['baseline_rss_bytes']==controls['rss']['delta_rss_bytes']
assert min(controls['rss']['delta_rss_bytes'],controls['python']['peak_python_bytes'],controls['memray_peak_bytes'])>=32*2**20
print(json.dumps(dict(source_sha256=E['original']['source_sha256'],archive_sha256={n:hashlib.sha256((ROOT/(n+'.zip')).read_bytes()).hexdigest()for n in roles},verification=verification,winners=stats,overlap=overlaps,controls=controls,memray_overlap_MiB=sample,replication_over_original_runtime_median_ratio={a:statistics.median(fold('replication','original',[a]))for a in sorted(alg)},scope_by_length={str(L):sum(k[2]==L for k in keys)for L in sorted({k[2]for k in keys})}),indent=2))
