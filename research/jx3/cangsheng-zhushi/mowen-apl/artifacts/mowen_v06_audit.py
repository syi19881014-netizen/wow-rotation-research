"""V0.6 reproducible reference audit and proxy event comparison.
No numerical DPS; timings are compatibility hypotheses, not confirmed game formulas.
"""
import csv,json,re,collections,heapq
from pathlib import Path
from mowen_apl_v05 import simulate
from mowen_v03_eval import reference,evaluate
from mowen_v05_report import case
from mowen_v04_report import qing
B=Path(__file__).parent; E=4479
raw=list(csv.DictReader(open(B/'mowen_reference_events.csv',encoding='utf-8-sig')))
p=json.loads((B/'mowen_v06_candidates.json').read_text())[0]['params'];ref=reference(); events=simulate(E,**p)[3]
def write(name,head,rows):
 with (B/name).open('w',encoding='utf-8-sig',newline='') as f:
  w=csv.writer(f);w.writerow(head);w.writerows(rows)
def charge_audit(e,n,h):
 q=2;ready=0;cl=-9999;violations=[];waits=[]
 for t,s,*_ in e:
  if s not in ('羽','孤影化双'):continue
  while q<2 and ready<=t:
   q+=1
   if q<2:ready+=h if ready<cl+128 else n
  if s=='孤影化双':cl=t;q=2;continue
  if q==0:violations.append((t,ready));continue
  if q==2:ready=t+(h if t<cl+128 else n)
  q-=1
 return violations
# Compare event rows and resource at the time of each modeled hit. Delayed sword timings inferred from this sample.
# No real damage amount, damage weighting, or assertion of exact game hit timing.
def sword_proxy(e,end):
 heap=[];seq=0;active=False;cl=-99999
 def push(t,priority,kind,value):
  nonlocal seq;seq+=1;heapq.heappush(heap,(t,priority,seq,kind,value))
 for t,a,k,q in e:push(t,2,'cast',(a,k))
 q=9;dot='';hits=collections.defaultdict(list)
 while heap:
  t,_,_,kind,v=heapq.heappop(heap)
  if t>=end:break
  if kind=='deer':q=max(0,q-1);continue
  if kind=='sword':hits[v].append(q);continue
  a,k=v
  if a=='孤影化双':cl=t;continue
  if a not in ('羽','商','角','宫','徵'):continue
  if active:
   if a=='徵':
    for _ in range(8):push(t+(43 if t<cl+128 else 56),1,'sword','青莲剑·徵（dot）')
   else:
    hits['青莲剑·'+a].append(q)
    if a=='商':push(t+17,1,'sword','青莲剑·商（dot）')
    if a=='角':
     interval=11 if t<cl+128 else 14
     for i in range(1,5):push(t+interval*i,1,'sword','青莲剑·角（dot）')
   active=False
  if a=='羽':active=True;q=min(9,q+1)
  elif a in ('商','角'):
   if dot and dot!=a:q=min(9,q+1);dot=''
   else:dot=a
  elif a=='宫':
   offsets=[5,10,16,21,26,32,37,42,48] if t<cl+128 else [7,14,21,28,35,43,51,59,67]
   for off in offsets[:k]:push(t+off,1,'deer',None)
 return hits
raws=collections.defaultdict(list)
for x in raw:
 if x['type']=='造成伤害':
  m=re.search(r'师襄_鹿鸣_(\d+)层',x['buffs']);raws[x['event']].append(int(m[1]) if m else 0)
v=evaluate(events,E);qdist=v['qdist'];rs=sword_proxy(ref,E);vs=sword_proxy(events,E)
rows=[]
for s in ['青莲剑·羽','青莲剑·商','青莲剑·商（dot）','青莲剑·角','青莲剑·角（dot）','青莲剑·徵（dot）','青莲剑·宫']:
 a=raws[s];b=rs[s];c=vs[s];rows.append([s,len(a),len(b),len(c),sum(a),sum(b),sum(c),json.dumps(dict(collections.Counter(a))),json.dumps(dict(collections.Counter(c)))])
write('mowen_v06_sword_audit.csv',['event','reference_raw_rows','reference_proxy_rows','v06_proxy_rows','reference_sum_qufeng','reference_proxy_sum_qufeng','v06_proxy_sum_qufeng','reference_q_histogram','v06_q_histogram'],rows)
print('sword audit',*rows,sep='\n')
write('mowen_v06_qufeng_audit.csv',['event','reference_count','v06_count','reference_sum_qufeng','v06_sum_qufeng','reference_histogram','v06_histogram'],[(a,len(raws[a]),len(qdist[a]),sum(raws[a]),sum(qdist[a]),json.dumps(dict(collections.Counter(raws[a]))),json.dumps(dict(collections.Counter(qdist[a]))) ) for a in ['羽','商','角','放鹿','斩长鲸'] if a in qdist])
rows=[case('reference',E,ref),case('v06',E,events)]
for n,h,c in [(144,116,900),(145,116,900),(146,116,900),(150,118,900),(153,119,919)]:rows.append(case(f'timing_{c}_{n}_{h}',E,simulate(E,**(p|dict(clone_cd=c,feather_cd=n,super_feather_cd=h)))[3]))
for sec in (260,280,300,330):rows.append(case(f'v06_{sec}s',sec*16,simulate(sec*16,**p)[3]))
write('mowen_v06_benchmark.csv',['case','frames','seconds','zhi_cast','clone_cast','whale_cast','small_snow_cast','gong_cast','yu_cast','shang_cast','jue_cast','zhi_hits_proxy','deer_hits_proxy','snow_settled','snow_layers','zhi_q9','whale_q9','snow_q9','gong3','gong5','gong9','qing_yu','qing_shang','qing_jue','qing_gong','qing_zhi','resource_mismatches'],rows)
for end in (E,4800):
 e=simulate(end,**p)[3];write('mowen_apl_v06_'+('280s' if end==E else '300s')+'.csv',['frame','seconds','skill','planned_deer_ticks','qufeng_before'],[(t,t/16,a,k,q) for t,a,k,q in e])
write('mowen_v06_snow.csv',['frame','seconds','type','layers','qufeng'],[(t,t/16,k,l,q) for t,k,l,q in v['settles']])
write('mowen_v06_cooldown_audit.csv',['normal_feather_frames','super_feather_frames','reference_illegal_casts_serial_hypothesis','first_violation'],[(n,h,len(a),str(a[0]) if a else '') for n,h in [(144,116),(145,116),(146,116),(147,116),(150,118),(153,119)] for a in [charge_audit(ref,n,h)]])
(B/'mowen_v06_params.json').write_text(json.dumps(p,ensure_ascii=False,indent=2),encoding='utf8')
print('charge audit',[(n,h,charge_audit(ref,n,h)[:3]) for n,h in [(146,116),(147,116),(150,118)]])
print('benchmark',*rows[:3],sep='\n')

# Ordinary DOT count only: six logical ticks per application, all remaining ticks burst on opposite note.
# Terminal residual uses observed 44-frame normal periodic interval and 2 immediate ticks per feather.
def dot_totals(e,end):
 d=None;remaining=0;next_tick=0;tot=collections.Counter()
 for t,a,*_ in e:
  while d and remaining and next_tick<=t:
   tot[d]+=1;remaining-=1;next_tick+=44
   if not remaining:d=None
  if a in ('商','角'):
   if d and d!=a:
    tot[d]+=remaining;tot[a]+=6;d=None;remaining=0
   else:d=a;remaining=6;next_tick=t+44
  elif a=='羽' and d:
   k=min(2,remaining);tot[d]+=k;remaining-=k
   if remaining==0:d=None
 while d and remaining and next_tick<end:
  tot[d]+=1;remaining-=1;next_tick+=44
 return tot
rawdot=collections.Counter()
for a,q in raws.items():
 m=re.fullmatch(r'([商角])（dot）·(\d+)跳',a)
 if m:rawdot[m[1]]+=len(q)*int(m[2])
write('mowen_v06_dot_totals.csv',['skill','reference_logical_ticks','reference_proxy_ticks','v06_proxy_ticks'],[(a,rawdot[a],dot_totals(ref,E)[a],dot_totals(events,E)[a]) for a in ('商','角')])
print('DOT counts',rawdot,dot_totals(ref,E),dot_totals(events,E))
